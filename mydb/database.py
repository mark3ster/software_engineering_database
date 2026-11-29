class Database:
    def __init__(self, path="data.db"):
        self.path = path
        self.index = {}  # key
        self.rebuild_index()


    def check_key(self, key):
        if key == "" or "," in key or "\n" in key:
            raise ValueError("Invalid key")

    def check_value(self, value):
        if "\n" in value or value == "__DELETED__":
            raise ValueError("Invalid value")

    def append_line(self, line):
        f = open(self.path, "a", encoding="utf-8", newline="\n")
        position = f.tell()
        f.write(line)
        f.close()
        return position

    def read_line(self, position):
        f = open(self.path, "r", encoding="utf-8", newline="\n")
        f.seek(position)
        line = f.readline()
        f.close()
        return line


    def rebuild_index(self):
        self.index = {}
        try:
            # newline="\n" so a line break is always 1 byte
            f = open(self.path, "r", encoding="utf-8", newline="\n")
        except FileNotFoundError:
            return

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
                    self.index[key] = position
            position = f.tell()
            line = f.readline()
        f.close()

    def set(self, key, value):
        self.check_key(key)
        self.check_value(value)

        position = self.append_line(key + "," + value + "\n")
        self.index[key] = position

    def get(self, key):
        result = None
        if key in self.index:
            line = self.read_line(self.index[key])
            line = line.rstrip("\n")
            result = line.split(",", 1)[1]
        return result

    def delete(self, key):
        self.check_key(key)

        # the file is append-only, so we add a line that says it is deleted
        if key in self.index:
            self.append_line(key + ",__DELETED__\n")
            del self.index[key]


    def list(self):
        result = {}
        for key in self.index:
            result[key] = self.get(key)
        return result
