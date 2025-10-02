from heapq import heappush, heappop, heapify
from collections import defaultdict
from bitarray import bitarray
import os

def huffmanCode(aDict):
    heap = [[freq, [aChar, ""]] for aChar, freq in aDict.items()]  #build a min-heap
    heapify(heap)
    while len(heap) > 1:
        lo = heappop(heap)  #pop least frequent, then heapify
        hi = heappop(heap)  #next least frequent, then heapify
        for pair in lo[1:]:
            pair[1] = '0' + pair[1]  #prefix '0'
        for pair in hi[1:]:
            pair[1] = '1' + pair[1]  #prefix '1'
        heappush(heap, [lo[0] + hi[0]] + lo[1:] + hi[1:])  #push combined
    return sorted(heappop(heap)[1:], key=lambda p: (len(p[-1]), p))

def generate_huffman_table(text):
    #Generate Huffman code table from the given text
    freq_table = defaultdict(int)
    for char in text:
        freq_table[char] += 1

    huffman_tree = huffmanCode(freq_table)
    huffman_table = {char: code for char, code in huffman_tree}
    return huffman_table

def zip(text, fileName, huffman):
    #Compress text using Huffman coding and save to a binary file
    encoded_text = ''.join(huffman[char] for char in text)  #Encode text
    bitarr = bitarray(encoded_text)

    with open(fileName + ".zip", "wb") as f:
        bitarr.tofile(f)

    print(f"Compressed file saved as {fileName}.zip")
    print(f"Size of compressed file: {os.path.getsize(fileName + '.zip')} bytes")

def unzip(zipFileName, huffman, zipSize):
    #Decompress a Huffman-coded binary file
    with open(zipFileName, "rb") as f:
        bitarr = bitarray()
        bitarr.fromfile(f)

    bitstream = bitarr.to01()  #Convert to bit string
    decoded_text = ""

    #Reverse Huffman table for decoding
    reverse_huffman = {code: char for char, code in huffman.items()}

    buffer = ""
    for bit in bitstream:
        buffer += bit
        if buffer in reverse_huffman:
            decoded_text += reverse_huffman[buffer]
            buffer = ""

    output_file = zipFileName.replace(".zip", ".unzipped.txt")
    with open(output_file, "w") as f:
        f.write(decoded_text)

    print(f"Decompressed file saved as {output_file}")
    print(f"Size of decompressed file: {os.path.getsize(output_file)} bytes")

def main():
    file_name = input("Enter a file name to encode: ")
    
    #Read input file
    with open(file_name, "r") as f:
        text = f.read()

    #Generate Huffman table
    huffman_table = generate_huffman_table(text)

    print("Character | Weight | Huffman Code")
    print("------------------------------------")
    for char, code in huffman_table.items():
        print(f"{repr(char):<10} | {text.count(char):<10} | {code}")

    #Expected cost analysis
    ascii_cost = len(text) * 8
    huffman_cost = sum(len(huffman_table[char]) * freq for char, freq in defaultdict(int, {char: text.count(char) for char in text}).items())
    efficiency = ((ascii_cost - huffman_cost) / ascii_cost) * 100

    print(f"Expected cost of Huffman code: {huffman_cost} bits")
    print(f"Expected cost of ASCII code: {ascii_cost} bits")
    print(f"Huffman efficiency improvement over ASCII: {efficiency:.2f}%")

    #Compress
    zip(text, file_name, huffman_table)

    #Decompress
    zip_size = os.path.getsize(file_name + ".zip")
    unzip(file_name + ".zip", huffman_table, zip_size)

if __name__ == "__main__":
    main()
