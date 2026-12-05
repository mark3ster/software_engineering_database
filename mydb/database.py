import os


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
        if "\n" in value or value == "__DELETED__":
            raise ValueError("Invalid value")

    def segment_path(self, name):
        return os.path.join(self.path, name)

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
        f = open(self.segment_path(name), "a", encoding="utf-8", newline="\n")
        position = f.tell()
        f.write(line)
        f.close()
        return position

    def read_line(self, name, position):
        f = open(self.segment_path(name), "r", encoding="utf-8", newline="\n")
        f.seek(position)
        line = f.readline()
        f.close()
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
            number = int(last[8:14]) + 1
            return "segment-" + str(number).zfill(6) + ".log"
        return last

    def write_line(self, line):
        name = self.choose_segment(line)
        position = self.append_line(name, line)
        return (name, position)


    def read_segment(self, name):
        # newline="\n" so a line break is always 1 byte
        f = open(self.segment_path(name), "r", encoding="utf-8", newline="\n")

        # tell() does not work with "for line in f", so we use readline()
        position = 0
        line = f.readline()
        while line != "":
            line = line.rstrip("\n")
            if "," in line:
                key, value = line.split(",", 1)
                if value == "__DELETED__":
                    if key in self.index:
                        del self.index[key]
                else:
                    self.index[key] = (name, position)
            position = f.tell()
            line = f.readline()
        f.close()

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
            line = line.rstrip("\n")
            result = line.split(",", 1)[1]
        return result

    def delete(self, key):
        self.check_key(key)

        # the files are append-only, so we add a line that says it is deleted
        if key in self.index:
            self.write_line(key + ",__DELETED__\n")
            del self.index[key]


    def list(self):
        result = {}
        for key in self.index:
            result[key] = self.get(key)
        return result
