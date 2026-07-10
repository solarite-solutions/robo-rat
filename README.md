# USB-Export

Beatgrid, BPM, One-Library Exporting Feature 

Note: Make Sure To Set Background Image It's In 3. Also if machine goes offline make sure to run init (double click) and make sure usb is attached djs_stick


**Flow Of Pipeline**

1. Convert FLAC to AIFF
In order for mik to embed hotcue in audio file format must be aiff
Flac files get added to temp folder on desktop


2. MIK Analysis
Checks for key & embeds hotcues into aiff files 


3. MIK DB Deletion/Init
Deletes DB from mik in order to remove old songs and init app


4. Hotcue Blanking (energy -> track_time)
Gets rid of annoying energy name replaces with track_time
Note to angel fix bug half of hotcues stayed old label.

5. OneLibrary USB Exporting 
djay Pro Analysis for bpm & beatgrid 
One Library gets zipped to djs_stick
temp folder contents remove
proc folder get usb contents then zips w/ 0 compression


