import os
os.chdir('wheat_normal')
i=1
for file in os.listdir():
    src=file
    dst="wheat_normal"+"_"+str(i)+".jpg"
    os.rename(src,dst)
    i+=1

