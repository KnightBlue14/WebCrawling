import sqlite3
import ollama
import hashlib
import os
import ffmpeg
import PIL

pic1 = '109-saint-tritona1.jpg'
pic2 = '222-saint-til-vorg1.jpg'
pic3 = '20260117230239_1.jpg'

music = ['The Eye of Judgment OST  Title LP.mp3']

pics = [pic1,pic2]

model = 'qwen3.5:4b'

def find_audio_length(file_path):
    probe = float(ffmpeg.probe('The Eye of Judgment OST  Title LP.mp3')['format']['duration'])
    seconds = probe/60
    return seconds

def compute_file_hash(file_path, algorithm='sha256'):
    hash_func = hashlib.new(algorithm)
    with open(file_path, 'rb') as file:
        # Read the file in chunks of 8192 bytes
        while chunk := file.read(8192):
            hash_func.update(chunk)
    return hash_func.hexdigest()


def table_setup():
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cards (
        id INTEGER NOT NULL PRIMARY KEY,
        cardset VARCHAR(6),
        name VARCHAR(100),
        carddesc VARCHAR(255),
        size VARCHAR(10),
        hash VARCHAR(64)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS glossary (
            id INTEGER NOT NULL PRIMARY KEY,
            term VARCHAR(20),
            termdesc VARCHAR(500)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trophies (
            id INTEGER NOT NULL PRIMARY KEY,
            trophy VARCHAR(6),
            tropdesc VARCHAR(500)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS music (
            id INTEGER NOT NULL PRIMARY KEY,
            name VARCHAR(6),
            length FLOAT,
            size VARCHAR(10),
            hash VARCHAR(64)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS concept (
            id INTEGER NOT NULL PRIMARY KEY,
            name VARCHAR(6),
            condesc VARCHAR(255),
            size VARCHAR(10),
            hash VARCHAR(64)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS wallpapers (
            id INTEGER NOT NULL PRIMARY KEY,
            name VARCHAR(50),
            walldesc VARCHAR(255),
            size VARCHAR(10),
            hash VARCHAR(64)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS gameplay (
            id INTEGER NOT NULL PRIMARY KEY,
            name VARCHAR(6),
            gamedesc VARCHAR(255),
            size VARCHAR(10),
            hash VARCHAR(64)
        )
    """)

def store_cards():
    count = 0
    for pic in pics:
        size = os.path.getsize(pic)
        count += 1
        name = pic.split('/')[0]
        hash = compute_file_hash(pic)
        desc = ollama.generate(model=model, prompt='Provide a short description of the character in the centre of the playing card. Do not refer to any IPs or properties. Be brief and direct.', images=[pic])
        desc_up = desc['response']
        cursor.execute('INSERT INTO cards (id,cardset,name,carddesc,size,hash) VALUES (?,?,?,?,?)',(count,'PSPDLC',name,desc_up,size,hash))

def store_music():
    count = 0
    for file in music:
        count += 1
        name = file.split('.')[0].replace(' ','-')
        length = find_audio_length
        size = os.path.getsize(file)
        hash = compute_file_hash(file)
        cursor.execute('INSERT INTO music (id,name,length,size,hash) VALUES (?,?,?,?,?)',(count,name,length,size,hash))

print('tables built')

connect = sqlite3.connect('judgement.db')

print('connected')

cursor = connect.cursor()

table_setup()

store_cards()

store_music()


connect.commit()

cursor.execute('SELECT * FROM cards')

print(cursor.fetchall())

connect.close()