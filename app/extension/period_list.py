"""Opens the quick period list of a data source, for the Jira and the JSM gadget tests."""
import json
import time

from selenium.webdriver.common.by import By

from util.project_paths import ENV_TAURUS_ARTIFACT_DIR

PERIOD = (By.ID, 'predefined-period')
THIS_WEEK = (By.CSS_SELECTOR, '.MuiMenu-list li[data-value=\'thisWeek\']')
OPEN_SECONDS = 3

RECORD_MOUSE = """
window.__periodMouse = [];
['mousedown', 'mouseup'].forEach(type => document.addEventListener(type, e => {
    const field = document.getElementById('predefined-period');
    window.__periodMouse.push({type, ms: Math.round(performance.now()), y: Math.round(e.clientY),
        fieldTop: field && Math.round(field.getBoundingClientRect().top), target: String(e.target.id || e.target.className || e.target.tagName)});
}, true));"""
STATE = """
const field = document.getElementById('predefined-period');
return {mouse: window.__periodMouse, fieldTop: field && Math.round(field.getBoundingClientRect().top), frameHeight: innerHeight,
    expanded: field && field.getAttribute('aria-expanded'), value: field && field.textContent, menus: document.querySelectorAll('.MuiMenu-list').length};"""


def open_period_list(page):
    """Clicks the field, and once more when the list is not open after OPEN_SECONDS, as a user does:
    under full load a first click can stay without effect. Each such click is written to period-list.log in the results."""
    page.wait_until_clickable(PERIOD)
    page.driver.execute_script(RECORD_MOUSE)
    page.wait_until_clickable(PERIOD).click()
    if page.became_visible_in_time(THIS_WEEK, OPEN_SECONDS):
        return
    state = page.driver.execute_script(STATE)
    with open(ENV_TAURUS_ARTIFACT_DIR / 'period-list.log', 'a') as log:
        log.write(json.dumps({'utc': time.strftime('%H:%M:%S', time.gmtime()), **state}) + '\n')
    page.wait_until_clickable(PERIOD).click()
    page.wait_until_visible(THIS_WEEK)
