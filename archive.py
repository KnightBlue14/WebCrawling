import sqlite3
import ollama
import hashlib
import os
import sys
from PIL import Image
import time
from mutagen.mp3 import MP3
from eyeofjudgement import get_glossary, get_trophies
from openai import OpenAI
from dotenv import load_dotenv
import base64

load_dotenv()

client = OpenAI(
    base_url="https://inference.hetzner.com/v1",
    api_key=os.getenv("HETZNER_KEY")
)

def LLMimage(picture,format):
    with open(f"{picture}", "rb") as image_file:
        b64_image = base64.b64encode(image_file.read()).decode("utf-8")
    response = client.chat.completions.create(
        reasoning_effort="low",
        model="Qwen/Qwen4-35B-A3B",
        messages=[
            {
            "role": "user",
            "content": [
                {"type": "text", "text": "Provide a short description of the image. Do not refer to any IPs or properties. Be brief and direct."},
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/{format};base64,{b64_image}",
                    },
                },
            ],
        }],
        )
    return response.choices[0].message.content

def LLMimageOllama(image):
    chat = ollama.generate(model=model, 
                    prompt='Provide a short description of the image. Do not refer to any IPs or properties. Be brief and direct.', 
                    images=[image])
    return chat['response']


model = 'qwen3.5:4b'

home = os.path.dirname(os.path.abspath(sys.argv[0]))

def demo_start():
    cursor.execute("""Drop TABLE IF EXISTS cards""")
    cursor.execute("""Drop TABLE IF EXISTS glossary""")
    cursor.execute("""Drop TABLE IF EXISTS trophies""")
    cursor.execute("""Drop TABLE IF EXISTS music""")
    cursor.execute("""Drop TABLE IF EXISTS concept""")
    cursor.execute("""Drop TABLE IF EXISTS gameplay""")
    cursor.execute("""Drop TABLE IF EXISTS wallpapers""")
    pass


def find_audio_length(file_path):
    audio = MP3(file_path)
    audio_info = audio.info
    duration = int(audio_info.length)
    return duration

def compute_file_hash(file_path, algorithm='sha256'):
    hash_func = hashlib.new(algorithm)
    with open(file_path, 'rb') as file:
        while chunk := file.read(8192):
            hash_func.update(chunk)
    return hash_func.hexdigest()

def find_res(file_path):
    file = Image.open(file_path)
    width, height = file.size
    res = str(width) + 'x' + str(height)
    return res

def table_setup():
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cards (
        id NOT NULL PRIMARY KEY,
        cardset VARCHAR(15),
        number INT(3),
        name VARCHAR(100),
        type VARCHAR(3),
        carddesc VARCHAR(255),
        size_KiB VARCHAR(10),
        res VARCHAR(9),
        hash VARCHAR(64)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS glossary (
            id NOT NULL PRIMARY KEY,
            term VARCHAR(20),
            termdesc VARCHAR(500)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trophies (
            id NOT NULL PRIMARY KEY,
            tier VARCHAR(8),
            trophy VARCHAR(6),
            tropdesc VARCHAR(500)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS music (
            id NOT NULL PRIMARY KEY,
            name VARCHAR(100),
            length FLOAT,
            size_KiB VARCHAR(10),
            hash VARCHAR(64)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS concept (
            id NOT NULL PRIMARY KEY,
            name VARCHAR(20),
            type VARCHAR(3),
            condesc VARCHAR(255),
            size_KiB VARCHAR(10),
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
            size_KiB VARCHAR(10),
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
            size_KiB VARCHAR(10),
            res VARCHAR(9),
            hash VARCHAR(64)
        )
    """)

    print('tables built')

def store_cards():
    cursor.execute("""
            SELECT id
            FROM cards
        """)
    table = cursor.fetchall()
    try:
        end = table[-1][0]
    except IndexError:
        end = 0
    count = 0
    home = os.path.dirname(os.path.abspath(sys.argv[0]))
    directory = os.listdir('EyeofJudgement/Cards')
    for folder in directory:
        pics = os.listdir(f'EyeofJudgement/Cards/{folder}')
        os.chdir(f'EyeofJudgement/Cards/{folder}')
        for pic in pics:
            count += 1
            if count <= end:
                print('Primary Key spot occupied, advancing...')
                pass
            else:
                size = os.path.getsize(pic)/1000
                res = find_res(pic)
                number = pic.split('-')[0]
                set = folder
                if folder == 'actioncards':
                    name = pic.split('.')[0]
                else:
                    name = '_'.join((pic).split('-')[1:]).split('.')[0]
                if name == '':
                    name = 'No_name_provided'
                type = pic.split('.')[1]
                hash = compute_file_hash(pic)
                desc = LLMimage(f'{pic}',type)
                cursor.execute('INSERT INTO cards (id, cardset, number, name, type, carddesc, size_KiB, res, hash) VALUES (?,?,?,?,?,?,?,?,?)',(count, set, number, name, type, desc, size, res, hash))
                connect.commit()                
        os.chdir(home)

def store_wallpaper():
    cursor.execute("""
        SELECT id
        FROM wallpapers
    """)
    table = cursor.fetchall()
    try:
        end = table[-1][0]
    except IndexError:
        end = 0
    directory = os.listdir('EyeofJudgement/Media/wallpapers')
    os.chdir('EyeofJudgement/Media/wallpapers')
    count = 0
    for pic in directory:
        size = os.path.getsize(pic)/1000
        count += 1
        if count <= end:
            print('Primary Key spot occupied, advancing...')
            pass
        else:
            if len(pic.split('_')) > 1:
                name = '_'.join(pic.split('_')[1:])
            else:
                name = pic.split('.')[0]
            type = pic.split('.')[1]
            hash = compute_file_hash(pic)
            res = find_res(pic)
            desc = LLMimage(f'{pic}',type)
            cursor.execute('INSERT INTO wallpapers (id, name, type, walldesc, size_KiB, res, hash) VALUES (?,?,?,?,?,?,?)',(count, name, type, desc, size, res, hash))
            connect.commit()    
    os.chdir(home)

def store_dfs():
    df_gloss = get_glossary()
    df_trop = get_trophies()
    count = 0
    for i, row in df_gloss.iterrows():
        count += 1
        index, term, termdesc = i, row[0], row[1]
        cursor.execute('INSERT INTO glossary (id,term,termdesc) VALUES (?,?,?)',(count,term,termdesc))
    count = 0
    for i, row in df_trop.iterrows():
        count += 1
        index, trophy, tropdesc, tier = i, row[0], row[1], row[2]
        cursor.execute('INSERT INTO trophies (id, tier, trophy, tropdesc) VALUES (?,?,?,?)',(count, tier, trophy, tropdesc))

def store_concept():
    cursor.execute("""
        SELECT id
        FROM concept
    """)
    table = cursor.fetchall()
    try:
        end = table[-1][0]
    except IndexError:
        end = 0
    directory = os.listdir('EyeofJudgement/Media/concept-art')
    os.chdir('EyeofJudgement/Media/concept-art')
    count = 0
    for pic in directory:
        size = os.path.getsize(pic)/1000
        count += 1
        if count <= end:
            print('Primary Key spot occupied, advancing...')
        pass
        name = pic.split('.')[0]
        type = pic.split('.')[1]
        hash = compute_file_hash(pic)
        desc = LLMimage(f'{pic}',type)
        res = find_res(pic)
        cursor.execute('INSERT INTO concept (id, name, type, condesc, size_KiB, res, hash) VALUES (?,?,?,?,?,?,?)',(count, name, type, desc, size, res, hash))
        connect.commit()    
    os.chdir(home)

def store_gameplay():
    cursor.execute("""
        SELECT id
        FROM gameplay
    """)
    table = cursor.fetchall()
    try:
        end = table[-1][0]
    except IndexError:
        end = 0
    directory = os.listdir('EyeofJudgement/Media/gameplay')
    os.chdir('EyeofJudgement/Media/gameplay')
    count = 0
    for pic in directory:
        count += 1
        if count <= end:
            print('Primary Key spot occupied, advancing...')
            pass
        else:
            size = os.path.getsize(pic)/1000
            name = pic.split('.')[0]
            type = pic.split('.')[1]
            hash = compute_file_hash(pic)
            res = find_res(pic)
            desc = LLMimage(f'{pic}',type)
            cursor.execute('INSERT INTO gameplay (id, name, type, gamedesc, size_KiB, res, hash) VALUES (?,?,?,?,?,?,?)',(count, name, type, desc, size, res, hash))
            connect.commit()    
    os.chdir(home)

def store_music():
    cursor.execute("""
        SELECT id
        FROM music
    """)
    table = cursor.fetchall()
    try:
        end = table[-1][0]
    except IndexError:
        end = 0
    directory = os.listdir('EyeofJudgement/Music')
    os.chdir('EyeofJudgement/Music')
    count = 0
    for file in directory:
        count += 1
        if count <= end:
            print('Primary Key spot occupied, advancing...')
            pass
        else:
            name = file.split('.')[0]
            length = find_audio_length(file)
            size = os.path.getsize(file)/1000
            hash = compute_file_hash(file)
            cursor.execute('INSERT INTO music (id,name,length,size_KiB, hash) VALUES (?,?,?,?,?)',(count,name,length,size, hash))
            connect.commit()    
    os.chdir(home)

connect = sqlite3.connect('judgement.db')

print('connected')

cursor = connect.cursor()

demo_start()

table_setup()

start = time.time()

store_cards()

store_wallpaper()

store_gameplay()

store_music()

store_concept()

store_dfs()

end = time.time()

print(f'{end - start:.2f}')

connect.commit()

connect.close()