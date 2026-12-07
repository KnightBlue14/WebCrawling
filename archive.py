import sqlite3
import ollama
import hashlib
import os
import ffmpeg
import PIL
from PIL import Image
import time

pic1 = '109-saint-tritona1.jpg'
pic2 = '222-saint-til-vorg1.jpg'
pic4 = '001-flame-magus2.jpg'

music = ['Eye of Judgment OST Title.mp3']

pics = [pic1,pic2,pic4]

model = 'qwen3.5:4b'

def demo_start():
    cursor.execute("""Drop TABLE IF EXISTS cards""")
    cursor.execute("""Drop TABLE IF EXISTS glossary""")
    cursor.execute("""Drop TABLE IF EXISTS trophies""")
    cursor.execute("""Drop TABLE IF EXISTS music""")
    cursor.execute("""Drop TABLE IF EXISTS concept""")
    cursor.execute("""Drop TABLE IF EXISTS gameplay""")
    cursor.execute("""Drop TABLE IF EXISTS wallpapers""")


def find_audio_length(file_path):
    probe = float(ffmpeg.probe(file_path)['format']['duration'])
    seconds = probe/60
    return seconds

def compute_file_hash(file_path, algorithm='sha256'):
    hash_func = hashlib.new(algorithm)
    with open(file_path, 'rb') as file:
        # Read the file in chunks of 8192 bytes
        while chunk := file.read(8192):
            hash_func.update(chunk)
    return hash_func.hexdigest()

def find_res(file_path):
    file = PIL.Image.open(file_path)
    width, height = file.size
    res = str(width) + 'x' + str(height)
    return res

def table_setup():
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cards (
        id NOT NULL PRIMARY KEY,
        cardset VARCHAR(6),
        number INT(3),
        name VARCHAR(100),
        type VARCHAR(3),
        carddesc VARCHAR(255),
        size VARCHAR(10),
        res VARCHAR(9),
        hash VARCHAR(64)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS glossary (
            term VARCHAR(20) NOT NULL PRIMARY KEY,
            termdesc VARCHAR(500)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trophies (
            trophy VARCHAR(6) NOT NULL PRIMARY KEY,
            tropdesc VARCHAR(500)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS music (
            id NOT NULL PRIMARY KEY,
            name VARCHAR(100),
            length FLOAT,
            size VARCHAR(10),
            hash VARCHAR(64)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS concept (
            id NOT NULL PRIMARY KEY,
            name VARCHAR(20),
            type VARCHAR(3),
            condesc VARCHAR(255),
            size VARCHAR(10),
            res VARCHAR(9),
            hash VARCHAR(64)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS wallpapers (
            id NOT NULL PRIMARY KEY,
            name VARCHAR(50),
            type VARCHAR(3),
            walldesc VARCHAR(255),
            size VARCHAR(10),
            res VARCHAR(9),
            hash VARCHAR(64)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS gameplay (
            id NOT NULL PRIMARY KEY,
            name VARCHAR(6),
            type VARCHAR(3),
            gamedesc VARCHAR(255),
            size VARCHAR(10),
            res VARCHAR(9),
            hash VARCHAR(64)
        )
    """)

    print('tables built')

def store_cards():
    count = 0
    for pic in pics:
        size = os.path.getsize(pic)/1000
        res = find_res(pic)
        count += 1
        number = pic.split('-')[0]
        name = '_'.join((pic).split('-')[1:]).split('.')[0]
        type = pic.split('.')[1]
        hash = compute_file_hash(pic)
        desc = ollama.generate(model=model, prompt='Provide a short description of the character in the centre of the playing card. Do not refer to any IPs or properties. Be brief and direct.', images=[pic])
        desc_up = desc['response']
        cursor.execute('INSERT INTO cards (id, cardset, number, name, type, carddesc, size, res, hash) VALUES (?,?,?,?,?,?,?,?,?)',(count,'PSPDLC', number, name, type, desc_up, size, res, hash))

def store_wallpaper():
    count = 0
    for pic in ['Card_Keeper_1600×1200.jpg']:
        size = os.path.getsize(pic)/1000
        count += 1
        name = '_'.join(pic.split('_')[0:-1])
        type = pic.split('.')[1]
        hash = compute_file_hash(pic)
        res = find_res(pic)
        desc = ollama.generate(model=model, prompt='Provide a short description of the image. Do not refer to any IPs or properties. Be brief and direct.', images=[pic])
        desc_up = desc['response']
        cursor.execute('INSERT INTO wallpapers (id, name, type, walldesc, size, res,hash) VALUES (?,?,?,?,?,?,?)',(count, name, type, desc_up, size, res, hash))

def store_concept():
    count = 0
    for pic in ['gallery071.jpg']:
        size = os.path.getsize(pic)/1000
        count += 1
        name = pic.split('.')[0]
        type = pic.split('.')[1]
        hash = compute_file_hash(pic)
        desc = ollama.generate(model=model, prompt='Provide a short description of the image. Do not refer to any IPs or properties. Be brief and direct.', images=[pic])
        desc_up = desc['response']
        res = find_res(pic)
        cursor.execute('INSERT INTO concept (id, name, type, condesc, size, res, hash) VALUES (?,?,?,?,?,?,?)',(count, name, type, desc_up, size, res, hash))

def store_gameplay():
    count = 0
    for pic in ['eoj06.png']:
        count += 1
        size = os.path.getsize(pic)/1000
        name = pic.split('.')[0]
        type = pic.split('.')[1]
        hash = compute_file_hash(pic)
        res = find_res(pic)
        desc = ollama.generate(model=model, prompt='Provide a short description of the image. Do not refer to any IPs or properties. Be brief and direct.', images=[pic])
        desc_up = desc['response']
        cursor.execute('INSERT INTO gameplay (id, name, type, gamedesc, size, res, hash) VALUES (?,?,?,?,?,?,?)',(count, name, type, desc_up, size, res, hash))

def store_music():
    count = 0
    for file in music:
        count += 1
        name = file.split('.')[0].replace(' ','-')
        length = find_audio_length(file)
        size = os.path.getsize(file)/1000
        hash = compute_file_hash(file)
        cursor.execute('INSERT INTO music (id,name,length,size, hash) VALUES (?,?,?,?,?)',(count,name,length,size, hash))

connect = sqlite3.connect('judgement.db')

print('connected')

cursor = connect.cursor()

demo_start()

table_setup()

start = time.time()

store_cards()

end = time.time()

print(f'{end - start:.2f}')

store_wallpaper()

store_gameplay()

store_music()

store_concept()


connect.commit()

# cursor.execute('SELECT * FROM cards')

# print(cursor.fetchall())

connect.close()