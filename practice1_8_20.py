from selenium import webdriver
from selenium.webdriver.common.by import By
 
driver = webdriver.Chrome()
driver.get("https://spiderbuf.cn/web-scraping-practice/scraper-practice-c01")
driver.find_element(By.XPATH,'/html/body/main/div[2]/div[3]/ul/li[50]/a').click()
driver.get("https://spiderbuf.cn/web-scraping-practice/scraper-practice-c01/mnist")
tr= driver.find_elements(By.XPATH,'//*[@class="table"]/tbody/tr')
print(len(tr))
num = 0
for td in tr:
    pix = int(td.find_element(By.XPATH,".//td[2]").text)
    num += pix
print(f"Pix1列的平均值：{num/30:.2f}")