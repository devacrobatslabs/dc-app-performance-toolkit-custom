import re
from locustio.common_utils import init_logger, jsm_agent_measure, run_as_specific_user  # noqa F401

logger = init_logger(app_type='jsm')


@jsm_agent_measure('locust_agent_app_specific_action')
# @run_as_specific_user(username='admin', password='admin')  # run as specific user
def app_specific_action(locust):
    r = locust.get('/app/get_endpoint', catch_response=True)  # call app-specific GET endpoint
    content = r.content.decode('utf-8')   # decode response content

    token_pattern_example = '"token":"(.+?)"'
    id_pattern_example = '"id":"(.+?)"'
    token = re.findall(token_pattern_example, content)  # get TOKEN from response using regexp
    id = re.findall(id_pattern_example, content)    # get ID from response using regexp

    logger.locust_info(f'token: {token}, id: {id}')  # log info for debug when verbose is true in jsm.yml file
    if 'assertion string' not in content:
        logger.error(f"'assertion string' was not found in {content}")
    assert 'assertion string' in content  # assert specific string in response content

    body = {"id": id, "token": token}  # include parsed variables to POST request body
    headers = {'content-type': 'application/json'}
    r = locust.post('/app/post_endpoint', body, headers, catch_response=True)  # call app-specific POST endpoint
    content = r.content.decode('utf-8')
    if 'assertion string after successful POST request' not in content:
        logger.error(f"'assertion string after successful POST request' was not found in {content}")
    assert 'assertion string after successful POST request' in content  # assertion after POST request

@jsm_agent_measure("locust_agent_app_property_action")
def app_property_action(locust):
    # Every gadget reads the app settings when it loads. Writing them needs a secure administrator session.
    # 404 is a normal answer: nothing saved yet, the gadget uses its defaults.
    url = "/rest/performance-objectives-for-jira/1.0/api/properties/general"
    with locust.client.get(url, catch_response=True) as r:
        if r.status_code in (200, 404):
            r.success()
            return
        r.failure(f"App settings unexpected response code: {r.status_code}")
        logger.error(f"App settings unexpected response code: {r.status_code}")
    raise AssertionError(f"App settings unexpected response code: {r.status_code}")


@jsm_agent_measure("locust_agent_app_license_action")
def app_license_action(locust):
    r = locust.get('/plugins/servlet/narasyst-performance-objectives/license', catch_response=True)  # call app-specific GET endpoint
    content = r.content.decode('utf-8')   # decode response content

    # logger.locust_info(f'App license check Locust Info')  
    # logger.info(f'App license check') 
    if '"status":"valid"' not in content:  # plain 'valid' would also accept "invalid"
        logger.error(f"The app licence is not valid: {content}")
    assert '"status":"valid"' in content  # assert specific string in response content
