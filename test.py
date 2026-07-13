### -*- coding: utf-8 -*-
### MLP for Pima Indians Dataset Serialize to JSON and HDF5
##import numpy as np
##from tensorflow.keras.models import Sequential
##from tensorflow.keras.layers import Conv2D, MaxPooling2D, Dense, Flatten
##from tensorflow.keras.preprocessing.image import ImageDataGenerator
##from keras.layers import Dense
##from keras.models import model_from_json
##import os
##import cv2
##
##json_file = open('model1.json', 'r')
##loaded_model_json = json_file.read()
##json_file.close()
##loaded_model = model_from_json(loaded_model_json)
### load weights into new model
##loaded_model.load_weights("model1.h5")
##print("Loaded model from disk")
##
####label=['burger','chicken briyani','dosa','idly','pizza','pongal','poori','white rice']
##
##def classify(img_file):
##    img_name = img_file
##    test_image = image.load_img(img_name, target_size = (128, 128))
##
##    test_image = image.img_to_array(test_image)
##    test_image = np.expand_dims(test_image, axis=0)
##    result = loaded_model.predict(test_image)
##    a=np.round(result[0][0])
##    b=np.round(result[0][1])
##    c=np.round(result[0][2])
##    d=np.round(result[0][3])
##    
##
##    print(a)
##    print(b)
##    print(c)
##    print(d)
##
##
##    if a == 1:
##        prediction = 'rice_abnormal'
##        print(prediction)
##        img = cv2.imread(img_name)
##        cv2.imshow("abnormal",img)
##        print(prediction,img_name)
##
##    elif b == 1:
##        prediction = 'rice_normal'
##        print(prediction)
##    elif c == 1:
##        prediction = 'wheat_abnormal'
##        print(prediction)
##    elif d  == 1:
##        prediction = 'wheat_normal'
##        print(prediction)
##    
##
##
##import os
##path = 'data/test'
##files = []
##for r, d, f in os.walk(path):
##   for file in f:
##     if '.jpg' in file:
##       files.append(os.path.join(r, file))
##
##for f in files:
##   classify(f)
##   print('\n')
##
# -*- coding: utf-8 -*-
# MLP for Pima Indians Dataset Serialize to JSON and HDF5

import numpy as np
import os
import cv2

from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Conv2D, MaxPooling2D, Dense, Flatten
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.preprocessing import image
from tensorflow.keras.models import model_from_json


# ---------------- LOAD MODEL ----------------

json_file = open('model1.json', 'r')
loaded_model_json = json_file.read()
json_file.close()

loaded_model = model_from_json(loaded_model_json)
loaded_model.load_weights("model1.h5")
print("Loaded model from disk")

loaded_model.compile(
    optimizer='adam',
    loss='categorical_crossentropy',
    metrics=['accuracy']
)


# ---------------- CLASSIFICATION FUNCTION ----------------

def classify(img_file):
    img_name = img_file

    test_image = image.load_img(img_name, target_size=(128, 128))
    test_image = image.img_to_array(test_image)
    test_image = np.expand_dims(test_image, axis=0)

    result = loaded_model.predict(test_image)

    a = np.round(result[0][0])
    b = np.round(result[0][1])
    c = np.round(result[0][2])
    d = np.round(result[0][3])

    print(a)
    print(b)
    print(c)
    print(d)

    if a == 1:
        prediction = 'rice_abnormal'
        print(prediction)
        img = cv2.imread(img_name)
        cv2.imshow("abnormal", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    elif b == 1:
        prediction = 'rice_normal'
        print(prediction)
        img = cv2.imread(img_name)
        cv2.imshow("normal", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    elif c == 1:
        prediction = 'wheat_abnormal'
        print(prediction)
        img = cv2.imread(img_name)
        cv2.imshow("abnormal", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()

    elif d == 1:
        prediction = 'wheat_normal'
        print(prediction)
        img = cv2.imread(img_name)
        cv2.imshow("normal", img)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


# ---------------- LOAD TEST IMAGES ----------------

path = 'data/test'
files = []

for r, d, f in os.walk(path):
    for file in f:
        if file.endswith('.jpg'):
            files.append(os.path.join(r, file))


# ---------------- RUN CLASSIFICATION ----------------

for f in files:
    classify(f)
    print('\n')

##
