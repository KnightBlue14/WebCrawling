# Web Crawling

In the age of AI, companies have used web crawlers, among many other methods, to scrape websites, using the output to train AI models. In addition, they have collectively been hoarding the resources to deploy said models, including GPUs, storage and, especially, RAM, forcing everyone else to fight over the scraps. As a result, many community led websites have been forced to shut their doors, due to, among other reasons, the increased cost of maintenance, with core components doubling, if not tripling, if not quintupling in price for regular consumers. 

This has prompted me to begin looking into my own web crawling and archiving solutions, to help preserve these archives in the event they cannot continue to operate. Success has been mixed, as some sites operate protections against such measures (as they should, for reasons I'll explain later), but others have either gone without or used more lenient security, usually due to the subject being so niche or the community so small that it isn't really necessary.

The general idea is that, rather than downloading files directly, requiring that download options are directly provided to the user, crawlers and scrapers will read through the contents of a webpage, identifying assets and media, then pull them to the user's machine. How exactly this is done will vary from site to site, but it generally follows the same formula.

In this repo, I have included a crawler for one such website, a fan archive site for a PS3 game called 'The Eye of Judgement'. I chose this subject as it is small and niche enough that it shouldn't cause problems, either for myself or the host, though I will also add other examples of code in the readme as reference for more advanced crawlers. I don't mean to imply that everything I do here will be the best way to do it, given how small this archive ultimately is, this is meant to serve as an example of how such a tool could be built.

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

As this title is split between 2 mediums, after enough time the physical cards will wear away, be torn, lost, etc., making collection and preservation difficult. Thankfully, there is a wordpress fan site with digital versions of all the cards, as well as other media, including wallpapers, promo art and the soundtrack. But, since there are over 300 cards, plus the extended media, saving all of these locally would be tedious. The scripts in this repo are intended to automate the process, creating a mini archive of abandoned media. One collects all of the cards, saves copies of written media (such as sample decks and the glossary of terms), and all of the extended media. The second takes those files, and sends information about them into a local database, allowing for information to be gathered without manually combing through the archive.

As we go through, I will explain what each function does, and why certain decisions were made for how they collect the media.

## eyeofjudgement.py

To start, we perform a simple health check, to see if the site is still up and running. If yes, continue, but if not, close gracefully. Otherwise, the program would hard crash. It's not much of an issue here, as it only needs to be run once to complete the archive, but if this were run through a schedule on a site that was being updated regularly, we would need to manually restart the process. We also create the main directory to store the output from our functions, skipping this step if it already exists, so that the files are stored in a designated space.

### Game Guide

From there, we begin cataloguing the site's contents, starting with the Game Guide section. There is a page for the manual, but that's locked behind an account, so I will be omitting it here, leaving us with the glossary and trophies. Since the pages are similarly built, just consisting of text, we could combine them into one function. However, I will be using two functions, which I'll explain in a moment.

I'll start with the glossary section, as it is simpler. When we use the requests tool, it returns the html for that page, which can then be fed into BeautifulSoup to provide a full breakdown of the page for parsing. In this case, I just want to copy the text, which is held in paragraph objects, represented in HTML by 'p'. Also, as it is text attached to the object, we need to specify that we just want the text, which gives us lists of 2 entries. As it is being presented line by line, with each title joined to the explanation, we can use a for loop to transfer this into a dataframe, which can then be saved to a csv or text file (or we can save it for a more interesting use case. I'll explain later).

As for trophies, we need to do something a bit different. Like before, each title and description is broken into sections, but we also have the tiers of trophies to account for (Bronze, Silver, Gold and Platinum). In practice, this means that some of the lists are now 4 entries long, and include entries we want to ignore. For the former, the trailing 2 entries make a trophy, so we can push copies of them into the next space, then remove them from the current place. Also, we can take the tier title, i.e. Bronze, and attach it to the modified list, meaning that each list now has the trophy tier attached. Finally, at every stage of the loop, we update the list at the relevant index, so that when we push it into it's own dataframe, it takes the modified dataset.

### Card Management

This part is pretty much the same as before - 3 pages of content are parsed through, text scraped, and saved to text files. In this case, we are grabbing tips for building decks (a translated  tip from the Playstation blog, by the game's director, Yusuke Watanabe), and some pre-built deck lists, both fan submitted and official. In all cases, this is just regular text, though some of the formatting is slightly diffferent, so each needs it's own chain of logic to parse properly, but it can all be kept in the same function.

### Cards

Now for the main event - the actual cards.

All in all, over 300 cards were produced for Eye of Judgement, across 3 main sets, plus promotional cards with alternate artwork, action cards, and digital-only DLC cards released for the PSP version of the game. So far, we've just been scraping text, but now we're downloading actual files, which come with their own consideratrions. 

Much like before, we need to scrape the page for the files we want, in this case images via the 'img' tag (I skip the very first one using a [1:] slice since it would also grab the banner image otherwise). From there, we grab the name of the card, and the image type, which in this case can be found from the same string (I can confirm from working with other sites that the type will not always be there, and will need to be scraped separately). However, it also includes the text
```
?w=107
```
This is an additional tag to scale down the image on the webpage. We could grab this version, but it would be smaller and pixelated compared to the original scan of the cards. We can replace this text with a blank space, then follow the embedded link back to the original, full size scan. Double check the link you are using in your case, to make sure you are getting the highest quality version. It will take up more space on your drive, but it will be actually useable if you want to recreate a physical copy. Once we perform a request on the card link (not doing another BeautifulSoup, as the card is the only thing on the page), we can then download the image.

Quick edit --- some of the PSP DLC cards download with just numbers for the name. This is because on the site itself, they don't have titles, so it refers to the asset number.

For organisation's sake, we can also set up a 'Cards' directory at the start of the function, and create a new one for each category of card at each stage of the main loop, so all of the cards are sorted properly. Use a try loop for this, as if you just try to create a directory when one already exists, the script will crash. This way, it will create the directory if it does not exist, and simply move on if it does. Likewise, using a try loop for the cards will skip over the file if it exists, preventing needless writing to your drive. Do note, however, that if the download is interrupted, it can result in a broken file, which will be unusable, but the script will treat it as an existing file, so it is good to have a measure in place to remove such files, such as the function below from another crawler I have built -

```
def failfile(directory):
    root = '{your_script_home_folder}'
    path = f"{directory}"
    obj = os.listdir(path)
    for entry in obj:
        file = root+path+'/'+entry
        size = os.path.getsize(file)
        if size == 0:
            try:
                os.remove(file)
            except IsADirectoryError:
                os.rmdir(file)
```

Having such a function saves you needing to manually find and delete the broken files

### Media

Similarly, we can grab some additional media. In this case, wallpapers, gameplay snippets, the soundtrack, and concept art (there is a video page, but it led to an embedded Youtube video that no longer works). Once again, we make sure to get the original scan, and sort them in their own directories.

### Music

The basic idea is the same here, but the setup is quite different. Before, all the files were stored on the wordpress address, and had the title, filetype and link embedded together. Here, though, we need to do a bit more legwork.

The files are embedded in players, with attached titles. After selecting for only the range we want, we can scrape the link and title of the track. We also need to account for separator lines by only checking lists of length greater than one, as these dividers appear as single-entry lists, and select 1st & 2nd from the back, rather than the first and second items, because there are also embedded images that don't actually append any text to the list, but do add another entry, resulting in a length of 3. We can't simply ignore these lists, as they still contain information we want, so we instead select in such a way that these unwanted entries are ignored.

From there, we can perform a request on the link, and download it with the title applied, unlike before where we already had the title. We also need to manually add the file type. They are all mp3 here, so hardcoding it would be fine, but on other sites with multiple media types, you would want to make this part variable. Otherwise, the file either might not download, or it wouldn't be written to the appropriate file type, resulting in it not working until you change it.

### Controller

Finally we can bring it all together in one controller function. To speed it up, I also first build a function to make use of multithreading, allowing all of the functions to run at once. On more robust sites, this will almost certainly trigger anti-bot protections, so either don't use it, or introduce a measure to slow down the scraping. One way to slow scraping would be to add a sleep command -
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

Worth pointing out, a major reason why such protections exist, beyond just copyright protection, is that persistent crawling will cause strain on the server hosting the site, as it needs to repeatedly load content quickly. Depending on the host, this can also incur additional costs, due to higher CPU usage. Again, this is a site that has stayed up for several years and only has a few hundred files, so this will not cause a major strain, but larger sites with more content will feel it. Just something to keep in mind if you want to build something similar for another site.

Back to the function, we set up threads for each stage, then start -
```
thread=Thread(target=function)
thread.start()
thread.join()
```
Adding the join command means that the script will wait until everything is done before proceeding.

Finally, we build our master command. We first perform our health check, heading off any further action if it cannot reach the website. Then, we create a directory to store everything, and move inside before completing all the functions, capped off with a completion message.

## Warehousing

Now that we have the files, they are available even if the website or wider internet is down. But, another problem presents itself. In this case, we have over 300 cards, plus associated materials lumped into folders. It's not that big a deal here, but if we had 10 times, or 100 times the number of files, now it's a major problem if we want to track down a specific one. This is what in data terms would be called a 'data lake'. What we want is a 'data warehouse'.

Warehousing involves taking unsorted information and storing it in a manner that makes it much easier to find. For instance, taking sales records and storing them in a relational SQL database, which links to customer information, banking details, staffing information, and so on. Every piece of information needed for the goal to function. Again, this would be dearly inefficient for this repo, it is meant to serve as an example of how this could be incorporated into the project timeline. We have made a start, by storing the files per category, but there is still some footwork to be done to find a specific one.

In this case, I will collect all of the information from the site, metadata and details from the asset files, and store them in a database. In practice, this would be done as part of the process, here I've broken them into 2 scripts for readability.

### SQL setup

TO start, we need to build a few functions to collect some new data - one to collect the hash for all of the files, one to 'read' the images, and one to check how long the audio files are. 

Hashing is useful because it allows us to 'translate' a file into unique machine-readable text, and it is consistent as long as the same algorithm is used (in this case, SHA256). This serves as a useful, if awkward label that can be used to tell images apart without relying on direct observation.

We also need to setup a connection to our database, using sqlite, which requires us to create a cursor object, to run SQL commands in the database. This will be how we move information from our python function into the database, and will allow us to do it iteratively. The actual setup is at the bottom of the page, where, like with our crawler, we refer to multiple pre-written functions.

#### To LLM or not LLM

This is also a chance to make use of an LLM - using a vision enabled model, I can generate descriptions of the image files, then push that description into the database. This has it's own concerns to keep in mind, such as how powerful a model you use vs time and resource usage, as well as checking that the descriptions are accurate. In my case I'm using a small qwen model, locally hosted, that uses 4GB of vram to run. Accuracy is mixed, it sometimes mistakes features (such as thinking a character's shield is an emblem) or simply gets details wrong (like thinking that two skeleton soldiers are wearing fututristic armour), but I'll still proceed with it because it's generally good enough at identifying the primary focuses, and it has no context for what it's describing anyway, so I lean towards being lenient here.

I have also included checkpoint functionality, meaning that you do not need to do the entire batch in one go. Instead, you can stop at, for instance, 55 of 100 entries. The script will then check against the database, and skip an entry if the corresponding id slot has already been filled. This does assume that all of the information you have entered is perfect, which is not ideal for enterprise scenarios or live updates, but it does mean you can let your machine take breaks between uploads. You could also just not use the LLM part of the script, which would lower power usage and reduce the time massively, which I have highlighted in my benchmark.txt file, but you then go without the image descriptions. How important they are is up to you. If you don't wish to use an LLM, there is an alternative version of this script that doesn't use it.

### Foundation

Now, we set up our tables. We start with the primary key. This is the identifier for each item in the table, meaning it has to be unique and not a null entry. Ideally, there would be a unique property of the file that we could refer to, and we would use that as the key. However, some items share their numbers with other items, they have similar sizes, and the hash of each file is 64 characters, making it unwieldy to use. So, I set up a simple count function to serve as the index, counting up over each item (again, this would not be advised in an enterprise setting, this just works fine here because we are dealing with a set number of files that will not change). What we add to each table depends on what we are interested in. In my case, I added some other fields to help bulk out the tables, such as resolution and size of image files.

It is also important to allocate space appropriatley. It would be easy to set a field to use VARCHAR (variable characters) and assign the maximum value possible, but this will set aside space we may not need. Instead, we need to figure out if any fields will not go above a certain number of characters, For example, LLM generated descriptions will not only vary in length, but we don't have much control over what the model will say, even with lower temperature settings, so we want to be more generous. By contrast, the type field will never go above 3, so we allocate a max space of 3. There are formats with more characters, such as webp, but in this case they are all jpg, png or mp3.

### Submission

Next, we begin sending the data into our database, starting with the store_card function. We first use the cursor to check how many entries we already have, and set the script to run through every file in each folder. Then, we count. If the count is lower than the number of entries in the database, the item is skipped. We do this for two reasons -
1. Each id needs to be unique, and each item is done in the same order, so if we try to push an item we've already pushed, it will not work. 
2. Each image file makes use of the LLM, which is more taxing on the system. Skipping the description generation stage means it will progress faster, and not use resources needlesly.

If we have not done the file already, we extract all the data we need, generate a description (if we want one), and push the information into the database. We also need to make sure that the INSERT command correctly matches the fields in the database, as the script will break if there is a mismatch, as well as make sure to commit the change.

We then do the same for the wallpapers, the concept art and the gameplay snippets. Music is similar, just not having a description and having different fields of interest.

For the glossary and trophies, we can import their two functions from our first script, pulling up the information as dataframes in this one. We can then iterate over them, pushing each row into their own table.

### Submission

Finally, we can set up our control stage. We first connect to the fatabase, delete the tables if we want to start over (if not, this line can just be commented out), then set up the empty tables. We then run all of our submission functions, with a time function for benchmarking, if that is of interest, and commiting the changes before closing the connection.

### Conclusion

With all of this, we have successfully scraped a website, archived the contents and pushed the information into a database, granting access to a local copy as protection against the site shutting it's doors. Again, this is a relatively simple example, with the most diffiuclt parts being working around the specific page formatting.

To reiterate, different websites will be built differently. I have built multiple crawlers for specific websites due to these differences, even though the fundamental idea is much the same. The major changes will come from what you are specifically after - you can include dates in names, you can add ways to automate cleanup, you can be more selective based on how the urls are setup, as long as the architecture of the website allows for it.

And once again, this repo is for educational purposes, and is not an endorsement of piracy. The example provided is for a game that is no longer supported by the creators.

## UPDATE - Hetzner API

Since beginning this project, Hetzner have made their inference API available, allowing for use of open LLMs. I have updated the archive file to use this model, though you can switch it back to Ollama by switching the function.

Since it is remote, the local resource usage is reduced to practically nill, and proceeds much faster than before. As you can see in the benchmarks.txt file, adding all of the wallpapers with descriptions took, on the high end, just shy of 150 seconds. With the API, that time was reduced to just over 30 seconds or roughly 0.2 times as long.

In terms of monetary cost, GLM-5.3-Flash runs at €0.12 per million input tokens and €0.48 per million output , while Qwen 4 runs at €0.066 input and €0.396 output. For this project, that is not much, only consuming €0.1 between them across my testing, including the final run for all tables, but for a larger project this would need to be monitored closely. Thankfully, Hetzner allows you to generate per project API keys, and set limits in their monitor usage, so you can easily set up railguards to limit spending.

Some quick notes for using an API in your scripts - in order to use the API with images, you need to pass either a url for the image, or encode the file to pass it the model. In my case, I used the latter -
```
def LLMimage(picture):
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
                        "url": f"data:image/jpeg;base64,{b64_image}",
                    },
                },
            ],
        }],
        )
    return response.choices[0].message.content
```

I also set the reasoning effort to low, as it saves both on time and tokens spent thinking. It does mean that the prompts are less tailored to the use case, so the model does reference the fact that the cards are playing cards or mentions logos in descriptions, but they are still accurate enough that I consider them fit for purpose.