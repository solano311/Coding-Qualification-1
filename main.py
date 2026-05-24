from html.parser import HTMLParser
from urllib import request

DOC_URL = "https://docs.google.com/document/d/e/2PACX-1vSZ9d7OCd4QMsjJi2VFQmPYLebG2sGqI879_bSPugwOo_fgRcZLAFyfajPWU91UDiLg-RxRD41lVYRA/pub"


def read_doc(doc_url: str):
    doc = request.urlopen(doc_url)
    doc_text = doc.read().decode("utf8")
    return doc_text


class DocParser(HTMLParser):
    table_tag = False
    table_line = []
    table_data = []

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            # start reading table
            self.table_tag = True
        elif tag == "tr":
            # new table row
            self.table_line = []

    def handle_endtag(self, tag):
        if tag == "table":
            # stop reading table
            self.table_tag = False
        elif tag == "tr":
            # store table line
            self.table_data.append(self.table_line)

    def handle_data(self, data):
        if self.table_tag:
            # store table cell data
            self.table_line.append(data)


def table_to_string(table: list):
    # reads the table data into a dictionary and the converts it into a string
    helper = dict()
    max_x = 0
    max_y = 0

    # drop the first table line (header)
    table.pop(0)

    for row in table:
        x = int(row[0])
        c = row[1]
        y = int(row[2])
        coord = (x, y)
        helper.setdefault(coord, c)
        if x > max_x:
            max_x = x
        if y > max_y:
            max_y = y

    text = ""
    for y in range(max_y, -1, -1):
        for x in range(max_x + 1):
            # insert character if it exists in the dict, otherwise insert space
            try:
                text += helper[(x, y)]
            except KeyError:
                text += " "
        # go to next line
        text += "\n"

    return text


def process_document(doc_url: str):
    # read from the web and feed into parser
    parser = DocParser()
    html_text = read_doc(doc_url)
    parser.feed(html_text)

    # convert table data into a string and print it
    drawing = table_to_string(parser.table_data)
    print(drawing)


def main():
    process_document(DOC_URL)


if __name__ == "__main__":
    main()
