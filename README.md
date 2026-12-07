# Web Crawling

In the age of AI, companies have used web crawlers, among many other methods, to scrape websites, using the output to train AI models. In addition, they have collectively been hoarding the resources to deploy said models, including GPUs, storage and, especially, RAM, forcing everyone else to fight over the scraps. As a result, many community led websites have been forced to shut their doors, due to, among other reasons, the increased cost of maintenance, with core compnents doubling, if not tripling, if not quintupling in price for regular consumers. 

This has prompted me to begin looking into my own web crawling and archiving solutions, to help preserve these archives in the event they cannot continue to operate. Success has been mixed, as some sites operate protections against such measures (as they should, for reasons I'll explain later), but others have either gone without or used more lenient security, usually due to the subject being so niche or the community so small that it isn't really necessary.

The general idea is that, rather than downloading files directly, requiring that download options are directly provided to the user, crawlers and scrapers will read through the contents of a webpage, identifying assets and media, then pull them to the user's machine. How exactly this is done will vary from site to site, but it generally follows the same formula.

In this repo, I have included a crawler for one such website, a fan archive site for a PS3 game called 'The Eye of Judgement'. I will also add other examples of code in the readme as reference for more advanced crawlers. I don't mean to imply that everything I do here will be the best way to do it, given how small this archive ultimately is, this is meant to serve as an example of how such a tool could be built.

## DISCLAIMER
This repo is for educational purposes, and is not affiliated with the website featured in the executable. That site is also for educational purposes only. All content mentioned is the property of their respective owners, including but not limited to -
```
Sony Computer Entertainment
Japan Studio
Hasbro
Wizards of the Coast
```
This repo is not intended to promote, engage in or assist with piracy, and any mentioned media will not be included in the repo.

## The target

The Eye of judgement was a game released for the PS3 in 2007, as a mixed-reality title. Using the PS3 camera accessory, players would lay out a mat and place cards into set zones, which would then be read by the camera to render a scene using the characters on the cards (making use of a system of QR codes printed on the cards, but mocked up to resemble a runic language). For this, cards were released in multiple sets, as is standard for a trading card game. There was also a follow-up version released on the PSP with it's own cards.

As this title is split between 2 mediums, after enough time the physical cards will wear away, be torn, lost, etc., making collection and preservation difficult. Thankfully, there is a wordpress fan site with digital versions of all the cards, as well as other media, including wallpapers, promo art and the soundtrack. But, since there are over 300 cards, plus the extended media, saving all of these locally would be tedious. The script in this repo is intended to automate the process, creating a mini archive of abandoned media. It collects all of the cards, saves copies of written media (such as sample decks and the glossary of terms), and all of the extended media.

As we go through, I will explain what each function does, and why certain decisions were made for how they collect the media.

## eyeofjudgement.py

To start, we perform a simple health check, to see if the site is still up and running. If yes, continue, but if not, close gracefully. Otherwise, the program would hard crash. It's not much of an issue here, as it only needs to be run once to complete the archive, but if this were run through a schedule on a site that was being updated regularly, we would need to manually restart the process. We also create the main directory to store the output from our functions, skipping this step if it already exists, so that the files are stored in a designated space.

### Game Guide

From there, we begin cataloguing the site's contents, starting with the Game Guide section. There is a page for the manual, but that's locked behind an account, so I will be omitting it here, leaving us with the glossary and trophies. Since the pages are similarly built, just consisting of text, we could combine them into one function. However, I will be using two functions, which I'll explain in a moment.

When we use the requests tool, it returns the html for that page, which can then be fed into BeautifulSoup to provide a full breakdown of the page for parsing. In this case, I just want to copy the text, which is held in paragraph objects, represented in HTML by 'p'. Also, once it is text attached to the object, we need to specify that we want the text. As it is being presented line by line, we can use a for loop to transfer this format into a text file.

Another note - on the webpages, certain lines are in bold, to denote either a new section or the name of a trophy. We can identify which of these lines are in bold, as they use their own tag, we can also write to the text file in bold, Making it a bit easier to read as intended. This is also why I split this section into two functions, as the layout of these two is different when accounting for the 'strong' tag. Otherwise, if you don't mind it all being the same format, you can combine the two functions and parse them in a loop.

### Card Management

This part is pretty much the same as before - 3 pages of content are parsed through, text scraped, and saved to text files. In this case, we are grabbing tips for building decks (a translated  tip from the Playstation blog, by the game's director, Yusuke Watanabe), and some pre-built deck lists, both fan submitted and official. In all cases, this is just regular text, so no parsing tricks here.

### Cards

Now for the main event - the actual cards.

All in all, over 300 cards were produced for Eye of Judgement, across 3 main sets, plus promotional cards with alternate artwork, action cards, and digital-only DLC cards released for the PSP version of the game. So far, we've just been scraping text, but now we're downloading actual files, which come with their own consideratrions. 

Much like before, we need to scrape the page for the files we want, in this case images via the 'img' tag (I skip the very first one using a [1:] slice since it would also grab the banner image otherwise). From there, we grab the name of the card, and the image type, which in this case can be found from the same string (I can confirm from working with other sites that the type will not always be there, and will need to be scraped separately). However, it also includes the text
```
?w=107
```
This is an additional tag to scale down the image on the webpage. We could grab this, but it would be smaller and pixelated compared to the original scan of the cards. We can replace this text with a blank space, then follow the embedded link back to the original, full size scan. Double check the link you are using in your case, to make sure you are getting the highest quality version. It will take up more space on your drive, but it will be actually useable. Once we perform a request on the card link (not doing another BeautifulSoup, as the card is the only thing on the page), we can then download the image.

Quick edit --- some of the PSP DLC cards download with just numbers for the name. This is because on the site itself, they don't have titles.

For organisation's sake, we can also set up a 'Cards' directory at the start of the function, and create a new one for each category of card at each stage of the main loop, so all of the cards are sorted properly. Use a try loop for this, as if you try to create a directory when one already exists, the script will crash. This way, it will create the directory if it does not exist, and simply move on if it does. Likewise, using a try loop for the cards will skip over the file if it exists, preventing needless writing to your drive. Do note, however, that if the download is interrupted, it can result in a broken file, which will be unusable, but the script will treat it as an existing file, so it is good to have a measure in place to remove such files.

### Media

Similarly, we can grab more additional media. In this case, wallpapers, gameplay snippets, the soundtrack, and concept art (there is a video page, but it led to an embedded Youtube video that no longer works). Once again, we make sure to get the original scan, and sort them in their own directories.

### Music

The basic idea is the same here, but the setup is quite different. Before, all the files were stored on the wordpress address, and had the title, filetype and link embedded together. Here, though, we need to do a bit mroe legwork.

The files are embedded in players, with attached titles. After selecting for only the range we want, we can scrape the link and title of the track. We also need to account for separator lines by only checking lists of length greater than one, as these dividers appear as single-entry lists, and select 1st & 2nd from the back, rather than the first and second items, because there are also embedded images that don't actually append any text to the list, but do add another entry, resulting in a length of 3. We can't simply ignore these lists, as they still contain information we want, so we instead select in such a way that these unwanted entries are ignored.

From there, we can perform a request on the link, and download it with the title applied, unlike before where we already had the title. We also need to manually add the file type. They are all mp3 here, so hardcoding it would be fine, but on other sites with multiple media types, you would want to make this part variable. Otherwise, the file either might not download, or it wouldn't be written to the appropriate file type, resulting in it not working until you change it.

### Archive

Finally we can bring it all together in one controller function. To speed it up, I also first build a function to make use of multithreading, allowing all of the functions to run at once. On more robust sites, this will almost certainly trigger anti-bot protections, so either don't use it, or introduce a measure to slow down the scraping. Again, this site specifically does not appear to have such measures, so it works fine here. One way to slow scraping would be to add a sleep command
```
for category in landingpage:
    check-for-info
    check-for-media-page-link
    for page in mediapages:
        request
        soup
        try
            download
        time.sleep(2)
    time.sleep(5)
```
which will cause the script to wait until the time has passed, though it will, obviously, take longer to complete the task. How long you find acceptable without being blocked will be up to you. 

Back to the function, we set up threads for each function, then start
```
thread=Thread(target=function)
thread.start()
thread.join()
...
next part
```
Adding the join command means that the script will wait until everything is done before proceeding.

Finally, we build our master command. We first perform our health check, heading off any further action if it cannot reach the website. Then, we create a directory to store everything, and move inside before completing all the functions, capped off with a completion message.

### Warehousing

Now that we have the files, they are available even if the website or wider internet is down. But, another problem presents itself. In this case, we have over 300 cards, plus associated materials lumped into folders. It's not that big a deal here, but if we had 10 times, or 100 times the number of files, now it's a major problem if we want to track down a specific one. This is what in data terms would be called a 'data lake'. What we want is a 'data warehouse'.

Warehousing involves taking unsorted information and storing it in a manner that makes it much easier to find. For instance, taking sales records and storing them in a SQL database, which links to customer information, banking details, staffing information, and so on. Every piece of information needed for the goal to function. Again, this would be dearly inefficient for this repo, it is meant to serve as an example of how this could be incorporated into the project timeline.

In this case, I will collect all of the information from the site, metadata and details from the asset files, and store them in a database. In practice, this would be done as part of the process, I've broken them into 2 scripts for readability.

### SQL setup

TO start, we need to build a few functions to collect some new data - one to collect the hash for all of the files, one to 'read' the images, and one to check how long the audio files are. 

Hashing is useful because it allows us to 'translate' an image into unique machine-readable text, and it is consistent as long as the same algorithm is used (in this case, SHA256). This means that if we want to search for a specific image, we can hash it and then search using that output to find the corresponding entry in our database.

This is also a chance to make use of an LLM - using a vision enabled model, I can generate descriptions of the image files, then push that description into the database. This has it's own concerns to keep in mind, such as how powerful a model you use vs time and resource usage, as well as checking that the descriptions are accurate. In my case I'm using a small qwen model, locally hosted, that uses 4GB of vram to run. Accuracy is mixed, it sometimes mistakes features or simply gets details wrong, but I'm prepared to be lenient here because it's generally good enough, and it has no context for what it's describing anyway.

