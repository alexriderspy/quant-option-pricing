"""Download the US stock market, every day since 1926, from the Kenneth R. French Data Library (Dartmouth)."""
import io
import urllib.request
import zipfile

URL = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_Factors_daily_CSV.zip"

if __name__ == "__main__":
    request = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(request).read())).extractall("data")
    print("saved")
