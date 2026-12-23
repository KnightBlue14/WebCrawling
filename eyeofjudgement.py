import requests
from bs4 import BeautifulSoup
import os
from threading import Thread
import sys
import pandas as pd
from pathlib import Path


def health_check():
    urlmain = 'https://theeyeofjudgment.wordpress.com/'
    response = requests.get(urlmain, timeout=10)
    response.raise_for_status()
    return response.status_code

def get_glossary():
        url = requests.get(f'https://theeyeofjudgment.wordpress.com/game-guide/glossary/')
        glosssoup = BeautifulSoup(url.text,'html.parser')
        # for line in glosssoup.find_all('p'):
        #     print(line.text)
        ptext = [line.text.split('\n') for line in glosssoup.find_all('p')][2:-8]
        df_gloss = pd.DataFrame(ptext)
        return df_gloss


def get_trophies():
    url = requests.get(f'https://theeyeofjudgment.wordpress.com/game-guide/trophy-guide')
    glosssoup = BeautifulSoup(url.text,'html.parser')
    ptext = [line.text.split('\n') for line in glosssoup.find_all('p')][:-9]
    for i in ptext:
        if len(i) > 2:
            next = ptext.index(i)+1
            istore1, istore2 = i[2],i[3]
            i.remove(i[3]), i.remove(i[2])
            ptext.insert(next,[istore1,istore2])
        if str.isupper(i[0]) == True:
            tier = i[0]
            i.remove(i[1]), i.remove(i[0])
        if len(i) > 0:
            i.append(tier)
        ptext[ptext.index(i)] == i
    df_trop = pd.DataFrame(ptext).dropna()
    return df_trop

# get_glossary()
# get_trophies()

def get_management():
    try:
        os.makedirs('Management')
    except FileExistsError:
        pass
    links = ['sample-decks','deck-building','pre-constructed-deck-list']
    for link in links:
        redact = 23
        if link == 'sample-decks':
            redact = 10
        elif link == 'pre-constructed-deck-list':
            redact = 7
        url = f'https://theeyeofjudgment.wordpress.com/deck-management/{link}/'
        u = requests.get(url)
        usoup = BeautifulSoup(u.text,'html.parser')
        ptext = [line.text.split('\n') for line in usoup.find_all('p')][:redact]
        count, writepre, writesam, writedeck = 0, 0, 0, 0
        textpre, textsam, textdeck = Path('prebuilt.txt'), Path('samples.txt'), Path('deckbuilding.txt')
        if textpre.is_file():
            writepre += 1
        if textsam.is_file():
            writesam += 1
        if textdeck.is_file():
            writedeck += 1
        titles, decks = [], []
        for p in ptext:
            if link =='pre-constructed-deck-list':
                if writepre == 0:
                    if len(p) > 30:
                        first, second, third = [],[],[]
                        ticker = 1
                        counter = 0
                        matches = [i+1 for i, item in enumerate(p) if item == '']
                        for i in p:
                            counter += 1
                            if counter in matches:
                                ticker += 1
                                continue
                            if ticker == 1:    
                                first.append(i)
                            if ticker == 2:    
                                second.append(i)
                            if ticker == 3:    
                                third.append(i)
                        first_title, second_title, third_title = first[0], second[0], third[0]
                        first.pop(0), second.pop(0), third.pop(0)
                        with open("prebuilt.txt", "a", encoding="utf-8") as f:
                                f.write(f"{first_title}\n")
                                f.write(f"{first}\n\n")
                                f.write(f"{second_title}\n")
                                f.write(f"{second}\n\n")
                                f.write(f"{third_title}\n")
                                f.write(f"{third}\n\n")
                                f.close()
                    else:
                        title = p[0]
                        p.pop(0)
                        with open("prebuilt.txt", "a", encoding="utf-8") as f:
                            f.write(f"{title}\n")
                            f.write(f"{p}\n\n")
                            f.close()
            elif link == 'deck-building':
                if writedeck == 0:
                    with open("deckbuilding.txt", "a", encoding="utf-8") as f:
                        f.write(f"{p}\n")
                        f.close()
            else:
                if len(p[0]) != 0:
                    if 'youtube' not in p[0]:
                        count += 1
                        if count % 2 != 0:
                            #print(p[0])
                            titles.append(p[0])
                        else:
                            #print(p)
                            decks.append(p)
        if writesam == 0:
            for title, deck in zip(titles,decks):
                with open("samples.txt", "a", encoding="utf-8") as f:
                    f.write(f"{title}\n")
                    f.write(f"{deck}\n\n")
                    f.close()


# get_management()


def get_cards():
    try:
        os.makedirs('Cards')
    except FileExistsError:
        pass
    links = ['set-1-cards','set-2-cards','set-3-cards','promo-card','psp-dlc','actioncards']
    for link in links:
        url = f'https://theeyeofjudgment.wordpress.com/card-list/{link}/'
        u = requests.get(url)
        usoup = BeautifulSoup(u.text,'html.parser')
        for src in usoup.find_all('img')[1:]:
            if src.get('src').split('/')[2] == 'theeyeofjudgment.wordpress.com':
                cardname = src.get('src').split('/')[7].replace('?w=107','')
                cardlink = src.get('src').replace('?w=107','')
                down = requests.get(cardlink,stream=True)
                try:
                    os.makedirs(f'Cards/{link}')
                except FileExistsError:
                    pass 
                if os.path.exists(f'Cards/{link}/{cardname}') == False:
                    file = open(f'Cards/{link}/{cardname}','wb')
                    file.write(down.content)
                    file.close()


def get_media():
    try:
        os.makedirs('Media')
    except FileExistsError:
        pass 
    links = ['concept-art','gameplay']
    for link in links:
        url = f'https://theeyeofjudgment.wordpress.com/card-list/{link}/'
        u = requests.get(url)
        usoup = BeautifulSoup(u.text,'html.parser')
        for src in usoup.find_all('img')[1:]:
            if src.get('src').split('/')[2] == 'theeyeofjudgment.wordpress.com':
                size = src.get('src').split('=')[1]
                cardname = src.get('src').split('/')[7].replace(f'?w={size}','')
                cardlink = src.get('src').replace(f'?w={size}','')
                down = requests.get(cardlink,stream=True)
                try:
                    os.makedirs(f'Media/{link}')
                except FileExistsError:
                    pass 
                if os.path.exists(f'Media/{link}/{cardname}') == False:
                    file = open(f'Media/{link}/{cardname}','wb')
                    file.write(down.content)
                    file.close()

def get_wallpaper():
    try:
        os.makedirs('Media')
    except FileExistsError:
        pass 
    url = f'https://theeyeofjudgment.wordpress.com/card-list/wallpapers/'
    link = 'concept-art'
    u = requests.get(url)
    usoup = BeautifulSoup(u.text,'html.parser')
    for name in usoup.find_all('dl'):
        fullname = name.text.strip().replace(' ','_').replace('×','x')
        src_link = name.find_all('a')
        type = src_link[0].get('href').split('.')[-1]
        down = requests.get(src_link[0].get('href'),stream=True)
        try:
            os.makedirs(f'Media/Wallpapers')
        except FileExistsError:
            pass 
        if os.path.exists(f'Media/Wallpapers/{fullname}.{type}') == False:
            file = open(f'Media/Wallpapers/{fullname}.{type}','wb')
            file.write(down.content)
            file.close()


def get_music():
    try:
        os.makedirs('Music')
    except FileExistsError:
        pass
    url = 'https://theeyeofjudgment.wordpress.com/media/soundtrack/'
    u = requests.get(url)
    usoup = BeautifulSoup(u.text,'html.parser')
    for song in usoup.find_all('p')[4:-13]:
        listing = song.text.split('\n')
        if len(listing) > 1:
            link = listing[-1]
            title = listing[-2].replace(' ','_')
            filetype = link.split('.')[-1]
            down = requests.get(link,stream=True)
            if os.path.exists(f'Music/{title}') == False:
                            file = open(f'Music/{title}.{filetype}','wb')
                            file.write(down.content)
                            file.close()

def multi():
    thread1 = Thread(target=get_glossary)
    thread2 = Thread(target=get_management)
    thread3 = Thread(target=get_cards)
    thread4 = Thread(target=get_media)
    thread5 = Thread(target=get_music)

    thread1.start()
    thread2.start()
    thread3.start()
    thread4.start()
    thread5.start()

    thread1.join()
    thread2.join()
    thread3.join()
    thread4.join()
    thread5.join()

def archive():
    if health_check() != 200:
        return 'The site is currently unavailable.'
    try:
        os.makedirs('EyeofJudgement')
    except FileExistsError:
        pass
    os.chdir('EyeofJudgement')
    multi()

    return print('All tasks completed')

# archive()




