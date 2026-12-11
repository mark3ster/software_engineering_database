import os

TOMBSTONE = "__DELETED__"


class Database:
    def __init__(self, path="data", max_segment_size=1048576):
        # path is a folder now, the segments are inside
        self.path = path
        self.max_segment_size = max_segment_size
        self.index = {}  # key -> (segment, position)
        self.rebuild_index()


    def check_key(self, key):
        if key == "" or "," in key or "\n" in key:
            raise ValueError("Invalid key")

    def check_value(self, value):
        if "\n" in value or value == TOMBSTONE:
            raise ValueError("Invalid value")

    def parse_line(self, line):
        # only the first comma splits, the value can have more
        parts = line.rstrip("\n").split(",", 1)
        return parts[0], parts[1]

    def segment_path(self, name):
        return os.path.join(self.path, name)

    def first_number(self, name):
        # "segment-000003-000004.log" -> 3
        return int(name[8:14])

    def last_number(self, name):
        # "segment-000003-000004.log" -> 4, "segment-000003.log" -> 3
        return int(name[-10:-4])

    def make_name(self, first, last):
        if first == last:
            return "segment-" + str(first).zfill(6) + ".log"
        return "segment-" + str(first).zfill(6) + "-" + str(last).zfill(6) + ".log"

    def generation(self, name):
        # we only merge segments with the same generation, so a segment of
        # generation g has 2^g small segments inside (1, 2, 4, 8...)
        size = self.last_number(name) - self.first_number(name) + 1
        generation = 0
        while size > 1:
            size = size // 2
            generation = generation + 1
        return generation

    def segment_names(self):
        names = []
        if not os.path.exists(self.path):
            return names
        for name in os.listdir(self.path):
            if name.startswith("segment-") and name.endswith(".log"):
                names.append(name)
        # 6 digits in the number, so sorting the names is enough
        names.sort()
        return names

    def append_line(self, name, line):
        with open(self.segment_path(name), "a", encoding="utf-8", newline="\n") as f:
            position = f.tell()
            f.write(line)
            # without fsync the line can stay in the OS buffer and be lost in a power cut
            f.flush()
            os.fsync(f.fileno())
        return position

    def read_line(self, name, position):
        with open(self.segment_path(name), "r", encoding="utf-8", newline="\n") as f:
            f.seek(position)
            line = f.readline()
        return line

    def choose_segment(self, line):
        names = self.segment_names()
        if names == []:
            os.makedirs(self.path, exist_ok=True)
            return "segment-000001.log"

        last = names[-1]
        size = os.path.getsize(self.segment_path(last))
        # bytes, not characters (ñ is 2 bytes)
        line_size = len(line.encode("utf-8"))
        # if the segment is empty the line goes there even if it is too big
        if size > 0 and size + line_size > self.max_segment_size:
            # the next number comes after the end of the last range
            number = self.last_number(last) + 1
            return self.make_name(number, number)
        return last

    def write_line(self, line):
        names = self.segment_names()
        name = self.choose_segment(line)
        position = self.append_line(name, line)
        # if we opened a new segment, the one before is closed now.
        # We merge after writing, so the active segment is never merged
        if len(names) > 0 and name != names[-1]:
            self.merge_segments()
        return (name, position)

    def merge_segments(self):
        closed = self.segment_names()[:-1]  # the last one is the active segment
        while len(closed) >= 2:
            older = closed[-2]
            newer = closed[-1]
            if self.generation(older) != self.generation(newer):
                break
            # a tombstone can only be dropped if the merge has the oldest segment
            includes_oldest = older == closed[0]
            self.merge(older, newer, includes_oldest)
            closed = self.segment_names()[:-1]

    def merge(self, older, newer, includes_oldest):
        # keep only the last line of each key
        lines = {}
        for name in [older, newer]:
            with open(self.segment_path(name), "r", encoding="utf-8", newline="\n") as f:
                for line in f:
                    key = line.split(",", 1)[0]
                    # delete first so the key moves to the end, the last line wins
                    lines.pop(key, None)
                    lines[key] = line

        new_name = self.make_name(self.first_number(older), self.last_number(newer))

        # 1. write everything in a temporary file and save it with fsync
        positions = {}
        with open(self.segment_path(new_name + ".tmp"), "w", encoding="utf-8", newline="\n") as f:
            for key, line in lines.items():
                if includes_oldest and line == key + "," + TOMBSTONE + "\n":
                    continue
                positions[key] = f.tell()
                f.write(line)
            f.flush()
            os.fsync(f.fileno())

        # 2. give it the range name
        os.replace(self.segment_path(new_name + ".tmp"), self.segment_path(new_name))

        # the keys that were in the old segments are now in the new one
        for key in self.index:
            if self.index[key][0] == older or self.index[key][0] == newer:
                self.index[key] = (new_name, positions[key])

        # 3. delete the old segments
        os.remove(self.segment_path(older))
        os.remove(self.segment_path(newer))

    def clean_folder(self):
        # 4. if the program stopped in the middle of a merge, we delete the
        # temporary files and the segments that are already inside a range
        if not os.path.exists(self.path):
            return
        for name in os.listdir(self.path):
            if name.endswith(".tmp"):
                os.remove(self.segment_path(name))
        names = self.segment_names()
        for name in names:
            for other in names:
                if other != name and self.first_number(other) <= self.first_number(name) and self.last_number(name) <= self.last_number(other):
                    os.remove(self.segment_path(name))
                    break


    def read_segment(self, name):
        # newline="\n" so a line break is always 1 byte
        with open(self.segment_path(name), "r", encoding="utf-8", newline="\n") as f:
            # tell() does not work with "for line in f", so we use readline()
            position = 0
            line = f.readline()
            while line != "":
                line = line.rstrip("\n")
                if "," in line:
                    key, value = self.parse_line(line)
                    if value == TOMBSTONE:
                        if key in self.index:
                            del self.index[key]
                    else:
                        self.index[key] = (name, position)
                position = f.tell()
                line = f.readline()

    def remove_half_written_line(self, name):
        # a line without "\n" at the end comes from a write that was cut,
        # we remove it so the next write is not glued to it.
        # Binary mode because the cut can be in the middle of a character
        with open(self.segment_path(name), "rb+") as f:
            content = f.read()
            if content.endswith(b"\n"):
                return
            # rfind gives -1 if there is no complete line, so the size is 0
            f.truncate(content.rfind(b"\n") + 1)
            f.flush()
            os.fsync(f.fileno())

    def rebuild_index(self):
        self.index = {}
        self.clean_folder()
        names = self.segment_names()
        # only the last segment receives writes, so only it can be cut
        if names:
            self.remove_half_written_line(names[-1])
        # oldest segment first, so the last line of a key wins
        for name in names:
            self.read_segment(name)

    def set(self, key, value):
        self.check_key(key)
        self.check_value(value)

        self.index[key] = self.write_line(key + "," + value + "\n")

    def get(self, key):
        result = None
        if key in self.index:
            name, position = self.index[key]
            line = self.read_line(name, position)
            _, result = self.parse_line(line)
        return result

    def delete(self, key):
        self.check_key(key)

        # the files are append-only, so we add a line that says it is deleted
        if key in self.index:
            self.write_line(key + "," + TOMBSTONE + "\n")
            del self.index[key]


    def list(self):
        result = {}
        for key in self.index:
            result[key] = self.get(key)
        return result
