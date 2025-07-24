from utlis.driver import Chrome_Driver
from bs4 import BeautifulSoup as bs
from time import sleep
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import Select
import logging
import os
import json
import colorlog

class M_Scorecard:
    driver = Chrome_Driver()
    handler = colorlog.StreamHandler()
    handler.setFormatter(colorlog.ColoredFormatter(
        '%(log_color)s%(levelname)s - %(message)s',
        log_colors={
            'DEBUG': 'cyan',
            'INFO': 'green',
            'WARNING': 'yellow',
            'ERROR': 'red',
            'CRITICAL': 'bold_red',
        }
    ))

    logger = colorlog.getLogger()
    logger.addHandler(handler)
    logger.setLevel(logging.DEBUG)
    username = 'govaho920@gmail.com'
    password = '12345678'
    all_href_to_dt = []
    
    def __init__(self,city,country,pages):
        self.city = city
        self.country = country
        self.pages = pages
    
    # login function
    def login(self):
        self.driver.get('https://www.mscorecard.com/mscorecard/login.php')
        sleep(2)
        try:
            email_input = WebDriverWait(self.driver,10).until(EC.visibility_of_element_located((By.CSS_SELECTOR,'input[type="email"]')))
            email_input.send_keys(self.username)
            sleep(1)
            try:
                pass_input = WebDriverWait(self.driver,10).until(EC.visibility_of_element_located((By.CSS_SELECTOR,'input[type="password"]')))
                pass_input.send_keys(self.password)
                sleep(1)
                try:
                    submit_btn = WebDriverWait(self.driver,10).until(EC.element_to_be_clickable((By.CSS_SELECTOR,'button[type="submit"]')))
                    submit_btn.click()
                    sleep(2)
                    logging.info('logged Into The System Happy Crashing')
                    self.driver.get('https://www.mscorecard.com/mscorecard/courses.php?CourseName=&Country=&SubmitButton=Search')
                    sleep(1)
                    self.search_page()
                except TimeoutException as e:
                    logging.error('Failed To Find Submit Button')    
            except TimeoutException as e:
                logging.error('Failed To Find Password Input')    
        except TimeoutException as e:
            logging.error('Failed To Find Email Input')    
        except Exception as e:
            logging.error('Failed To Log In System')
    
    # main_scrapping
    def search_page(self):
        try:
            self.driver.get('https://www.mscorecard.com/mscorecard/courses.php')
            sleep(2)
            
            try:
                SERCH_CITY = WebDriverWait(self.driver,10).until(EC.visibility_of_element_located((By.CSS_SELECTOR,'input#CourseName')))
                SERCH_CITY.send_keys(self.city)

                try:
                    SERCH_COUNTRY = WebDriverWait(self.driver,10).until(EC.visibility_of_element_located((By.CSS_SELECTOR,'select#Country')))
                    select = Select(SERCH_COUNTRY)
                    select_text = self.country.capitalize()
                    select.select_by_visible_text(select_text)

                    try:
                        HIT_SEARCH = WebDriverWait(self.driver,10).until(EC.visibility_of_element_located((By.CSS_SELECTOR,'button[name="SubmitButton"]')))
                        HIT_SEARCH.click()
                        sleep(2)
                        
                    except TimeoutException:
                        logging.error('Hit Search Failed To Click')     

                except TimeoutException as e:
                     logging.error('We Could Found SERCH_CITY Input : )')   

            except TimeoutException as e:
                logging.error('We Could Found SERCH_CITY Input : )')
                    
            
            html = self.driver.page_source
            soup = bs(html,'html.parser')
            all_selects = soup.find_all('select', class_='form-control')
            total_paginations = 1
            if len(all_selects) > 2:
                get_last_select_box = all_selects[2]
                get_all_pages = len(get_last_select_box.find_all('option'))
                print(get_all_pages)

                total_paginations = min(get_all_pages, self.pages)
                            
            for page in range(1,total_paginations+1):
                        html = self.driver.page_source
                        soup = bs(html,'html.parser')
                        get_all_a = soup.find_all('a',class_='no-hover')
                        if get_all_a:
                            for anchor in get_all_a:
                                base_url = 'https://www.mscorecard.com/mscorecard/' + anchor.get('href') 
                                print(base_url)
                                self.all_href_to_dt.append(base_url)
                            sleep(2)
                            base_url = 'https://www.mscorecard.com/mscorecard/courses.php?page='+str(page)+'&CourseName=&Country=&SubmitButton=Search'
                            self.driver.get(base_url)
                        else:
                         logging.error('get_all_a missing in page no ',page)    
                    
            for href in self.all_href_to_dt:
                        try:
                            self.get_detail(href)
                        except Exception as e:
                            logging.error('Loop Failed To Run Over The href',e)              
            
        except Exception as e:
            logging.error('Error Comes From search_page' , e)  
            
    def get_detail(self,url):
        try:
            self.driver.get(url)
            sleep(3)
            name = self.driver.title
            location = None
            address = None
            description = None
            slope_rating = None
            course_rating = None
            hole_count = 0
            tees = None
            holes = []
            
            html = self.driver.page_source
            soup = bs(html,'html.parser')

            get_address = soup.find('div',class_='col-md-4')
            if get_address:
                address = get_address.text.split(',')[-1]
                location = get_address.text
            else:
                self.logger.warning('Could Not Find The Address')
            
            get_slop_rating_td =  soup.find_all('tr',class_='nonfocus')[-2]
            get_slop_rating_td = get_slop_rating_td.find_all('td')[1]

            course_rating = get_slop_rating_td.get_text(strip=True).split('/')[0] if get_slop_rating_td else None
            slope_rating = get_slop_rating_td.get_text(strip=True).split('/')[-1] if get_slop_rating_td else None
            
            # hole count
            get_score_card_table = soup.find('table',class_='scorecardtable')
            if get_score_card_table:
                hole_count = len(get_score_card_table.find_all('tr',class_='nonfocus')) -2 
            else:
                self.logger.error('get_score_card_table failed to find by soup')    

            # tees    
            get_first_td_get_score_card_table = get_score_card_table.find_all('tr',class_='total')[0]
            get_second_td_get_score_card_table = get_score_card_table.find_all('tr',class_='total')[1]
            col_index = 0
            for cell in get_first_td_get_score_card_table.find_all('td'):
                text = cell.get_text(strip=True)
                col_span = int(cell.get('colspan',1))

                if text.lower() == 'tees':
                    start = col_index
                    end = col_index+col_span
                    tees = [get_second_td_get_score_card_table.find_all('td')[i].get_text(strip=True) for i in range(start,end)]
                    break   

                col_index +=col_span
            
            tee_header = get_second_td_get_score_card_table.find_all('td')
            td_labels = []
            for td in tee_header:
                text = td.get_text(strip=True)
                if text.lower() not in ['hole', 'par', 'si']:
                    td_labels.append(text)   
                    
            get_all_rows = get_score_card_table.find_all('tr',class_='nonfocus')[0:-2]
            for row in get_all_rows:
                tds = row.find_all('td')

                if not tds and not tds[0].get_text(strip=True).isdigit():
                    continue

                holes_data = {
                    'hole' : tds[0].get_text(strip=True),
                    'par' : tds[1].get_text(strip=True),
                    'si' : tds[2].get_text(strip=True),
                    'yardage' : {}
                }
                
                for idx,label in enumerate(td_labels):
                    td_index = 3+idx
                    if td_index < len(tds):
                        yardage = tds[td_index].get_text(strip=True)
                        holes_data['yardage'][label] = yardage 
                
                holes.append(holes_data)              
            
            self.save_to_json({
            'name': name,
            'location': location,
            'address': address,
            'description': description,
            'slope_rating': slope_rating,
            'course_rating': course_rating,
            'hole_count': hole_count,
            'tees': tees,
            'holes': holes,
            'url': url
        })
            
            
        except Exception as e:
            self.logger.error('Error In Extracting Get Detail ',e)    
    
    def save_to_json(self, data, filename='mscorecard_courses.json'):
        """Append course data to a JSON file."""
        try:
            # Check if file exists and load existing data
            if os.path.exists(filename):
                with open(filename, 'r', encoding='utf-8') as file:
                    try:
                        existing_data = json.load(file)
                    except json.JSONDecodeError:
                        existing_data = []
            else:
                existing_data = []

            existing_data.append(data)

            with open(filename, 'w', encoding='utf-8') as file:
                json.dump(existing_data, file, ensure_ascii=False, indent=4)

            self.logger.info(f"Saved data to {filename}")
        except Exception as e:
            self.logger.error("Failed to save data to JSON: %s", e)                       

            
