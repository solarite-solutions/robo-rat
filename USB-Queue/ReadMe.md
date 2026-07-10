# ReadMe USB-Queue
Please Read in order to understand the flow/sequence.
This is USB-Queue a queue system made for the one library USB-export. For **USB-Queue** to work the **USB-Export** needs to be setup on a Mac Machine preferably **M1**  **ARM Based** ;-; ('running **2018 mac-mini intel x86**)


The files are shared through LAN (**AT&T Router/Modem**) using **rsync** and keys have generated for both systems 
**server--------->mac-mini**

running in bash USB-Queue 
Process ID (PID): 249137

There are 3 python files/scripts & service.env: ---

    **sender .py**
    *rsync one zip to the Mac mini.*

    **service .py**
    *Zip all FLACs in inbox/ into outbox/, then remove originals.*

    **watcher .py**
    *watches & logs transfers*

    **service .env**
    *contains name, ip , destination folder of mac-mini*

> [NOTE:ANGEL]  > / might just use **aiff** as import file format in order to save conversion time + zipping. 
> / also set up deletion **cron job** in order to free up space in after conversions in directory  **/sent & /fulfil** 
> / need to add support for more one than zip & add naming method so more than one can exist at a time
> / catalogs batches in /sent
> / weird char's in file name can lead to bug where files on rekordbox aren't able to be found file format conversion issue/bug


## STEP 1
Files (**FLAC**) go into to dictionary **/home/devbob/USB-Queue/inbox**

## STEP 2
Afterwards the inbox zip gets sent over to **/home/devbob/USB-Queue/outbox** after originals files get removed 

## STEP 3 
**/home/devbob/USB-Queue/outbox**   -------------------->  **MAC_DEST="/Users/admin/Desktop/inbox/"**
zip goes into both **/home/devbob/USB-Queue/sent** and transfers to MAC inbox folder for USB processing

## STEP 4 
USB-Export process begins then sends back one-library as a zip to the directory 
**/home/devbob/USB-Queue/fulfil**
*done...*
```
