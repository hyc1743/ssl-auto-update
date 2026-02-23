"""
宝塔面板 API 交互模块
"""
import hashlib
import time
import requests
import json


class BaoTaPanelAPI:
    def __init__(self, panel_url: str, api_key: str):
        """
        初始化宝塔面板 API

        :param panel_url: 宝塔面板地址，如 https://your-server-ip:8888
        :param api_key: API密钥
        """
        self.panel_url = panel_url.rstrip('/')
        self.api_key = api_key

    def _make_request(self, endpoint: str, data: dict = None) -> dict:
        """
        发送请求到宝塔面板

        :param endpoint: API端点
        :param data: 请求数据
        :return: 响应数据
        """
        if data is None:
            data = {}

        # 添加时间戳和签名
        request_time = str(int(time.time()))
        request_token = hashlib.md5(
            f"{request_time}{self.api_key}".encode()
        ).hexdigest()

        data['request_time'] = request_time
        data['request_token'] = request_token

        url = f"{self.panel_url}{endpoint}"

        try:
            response = requests.post(
                url,
                data=data,
                timeout=30,
                verify=False  # 忽略SSL证书验证
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"宝塔面板API请求失败: {e}")

    def get_site_list(self) -> list:
        """
        获取网站列表

        :return: 网站列表
        """
        result = self._make_request('/site?action=GetSites', {
            'p': 1,
            'limit': 1000,
            'type': -1,
            'order': 'id',
            'tojs': 'GetSites'
        })

        if isinstance(result, dict) and 'data' in result:
            return result['data']
        return []

    def set_site_ssl(self, site_id: int, cert_content: str, key_content: str) -> bool:
        """
        为网站设置SSL证书

        :param site_id: 网站ID
        :param cert_content: 证书内容
        :param key_content: 私钥内容
        :return: 是否成功
        """
        data = {
            'type': '1',
            'siteName': str(site_id),
            'key': key_content,
            'csr': cert_content
        }

        result = self._make_request('/site?action=SetSSL', data)
        return result.get('status') == True or result.get('status') == 1

    def set_panel_ssl(self, cert_content: str, key_content: str) -> bool:
        """
        设置面板登录SSL证书

        :param cert_content: 证书内容
        :param key_content: 私钥内容
        :return: 是否成功
        """
        data = {
            'cert_data': cert_content,
            'key_data': key_content
        }

        result = self._make_request('/config?action=SetPanelSSL', data)
        return result.get('status') == True or result.get('status') == 1

    def get_site_by_domain(self, domain: str) -> dict:
        """
        根据域名获取网站信息

        :param domain: 域名
        :return: 网站信息
        """
        sites = self.get_site_list()
        for site in sites:
            if site.get('name') == domain:
                return site
        return None
