#!/bin/bash

set -e

echo "Cleaning..."

rm -rf package
rm -f chatbot.zip

mkdir package

echo "Installing dependencies..."

pip3 install \
-r requirements.txt \
-t package

echo "Copying source..."

cp *.py package/

cd package

echo "Creating zip..."

zip -r ../chatbot.zip .

cd ..

echo "Done!"