FROM python:3.12-slim

WORKDIR /usr/src/app 

COPY requirement.txt ./
RUN pip install --no-cache-dir -r requirement.txt

COPY . .

CMD ["uvicorn", "main1:app", "--host", "0.0.0.0", "--port", "8000"]