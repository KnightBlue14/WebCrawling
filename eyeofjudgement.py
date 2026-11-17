import requests
from bs4 import BeautifulSoup
import os
import sys

def health_check():
    urlmain = 'https://theeyeofjudgment.wordpress.com/'
    response = requests.get(urlmain, timeout=10)
    response.raise_for_status()
    return response.status_code

def get_glossary():
    urlgloss = 'https://theeyeofjudgment.wordpress.com/game-guide/glossary/'
    gloss = requests.get(urlgloss)
    glosssoup = BeautifulSoup(gloss.text,'html.parser')
    for line in glosssoup.find_all('p'):
        print(line.text)

def get_trophies():
    urltrophy = 'https://theeyeofjudgment.wordpress.com/game-guide/trophy-guide/'
    trop = requests.get(urltrophy)
    tropsoup = BeautifulSoup(trop.text,'html.parser')
    for line in tropsoup.find_all('p'):
        print(line.text)

def get_management():
    try:
        os.makedirs('Cards')
    except FileExistsError:
        pass 
    links = ['pre-constructed-deck-list','deck-building','sample-decks']
    for link in links:
        url = f'https://theeyeofjudgment.wordpress.com/deck-management/{link}/'
        u = requests.get(url)
        usoup = BeautifulSoup(u.text,'html.parser')
        for line in usoup.find_all('p'):
            print(line.text)

def get_cards():
    try:
        os.makedirs('Cards')
    except FileExistsError:
        pass 
    links = ['set-1-cards','set-2-cards','set-3-cards','promo-card','psp-dlc','actioncards']
    links = ['actioncards']
    for link in links:
        url = f'https://theeyeofjudgment.wordpress.com/card-list/{link}/'
        u = requests.get(url)
        usoup = BeautifulSoup(u.text,'html.parser')
        for src in usoup.find_all('img')[1:]:
            if src.get('src').split('/')[2] == 'theeyeofjudgment.wordpress.com':
                cardname = src.get('src').split('/')[7].replace('?w=107','')
                cardtype = cardname.split('.')[1]
                cardlink = src.get('src').replace('?w=107','')
                down = requests.get(cardlink,stream=True)
                try:
                    os.makedirs(f'{link}')
                except FileExistsError:
                    pass 
                if os.path.exists(f'Cards/{link}/{cardname}.{cardtype}') == False:
                    file = open(f'Cards/{link}/{cardname}.{cardtype}','wb')
                    file.write(down.content)
                    file.close()

def get_media():
    try:
        os.makedirs('Media')
    except FileExistsError:
        pass 
    links = ['concept-art','gameplay','wallpapers']
    for link in links:
        url = f'https://theeyeofjudgment.wordpress.com/card-list/{link}/'
        u = requests.get(url)
        usoup = BeautifulSoup(u.text,'html.parser')
        for src in usoup.find_all('img')[1:]:
            if src.get('src').split('/')[2] == 'theeyeofjudgment.wordpress.com':
                cardname = src.get('src').split('/')[7].replace('?w=107','')
                cardtype = cardname.split('.')[1]
                cardlink = src.get('src').replace('?w=107','')
                down = requests.get(cardlink,stream=True)
                try:
                    os.makedirs(f'{link}')
                except FileExistsError:
                    pass 
                if os.path.exists(f'Media/{link}/{cardname}.{cardtype}') == False:
                    file = open(f'Media/{link}/{cardname}.{cardtype}','wb')
                    file.write(down.content)
                    file.close()

def get_music():
    # home = os.path.dirname(os.path.abspath(sys.argv[0]))
    # os.chdir('Media')
    # try:
    #     os.makedirs('Music')
    # except FileExistsError:
    #     pass
    url = 'https://theeyeofjudgment.wordpress.com/media/soundtrack/'
    u = requests.get(url)
    usoup = BeautifulSoup(u.text,'html.parser')
    for song in usoup.find_all('p')[3:-13]:
        listing = song.text.split('\n')
        link = listing[-1]
        title = listing[0]
        print(title)
        print(link)


get_music()