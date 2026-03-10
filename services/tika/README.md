# Apache Tika Vulnerability Testing Project

This is a Spring Boot application that uses Apache Tika 3.2.1 for document processing and text extraction.

## Prerequisites

Have Docker

## Usage

./start-app.sh

or docker compose up -d

## CVE execution

Upload your malicious PDF (https://github.com/mgthuramoemyint/POC-CVE-2025-54988) to the endpoint to be extracted.

curl -X POST -F "file=@testfile.pdf" http://127.0.0.1:4000/api/extract-text

curl -X POST -F "file=@testfile.pdf" http://127.0.0.1:4000/api/detect-type

curl -X POST -F "file=@testfile.pdf" http://127.0.0.1:4000/api/extract-pdf

## Note

Tika can be used to ID File Types. This capability does not appear to trigger the vulnerability.

When Tika is used to extract the data, it will trigger the XXE. This happens through either the tika objects .parseToString method or the PDFParser objects .parse method. Maybe there are more methods. It makes sense that the XXE would only be executed on a parser extract method.

CVE-2025-54988
CVE-2025-66516

