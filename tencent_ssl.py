"""
腾讯云 SSL 证书管理模块
"""
import json
from tencentcloud.common import credential
from tencentcloud.common.exception.tencent_cloud_sdk_exception import TencentCloudSDKException
from tencentcloud.ssl.v20191205 import ssl_client, models


class TencentSSLManager:
    def __init__(self, secret_id: str, secret_key: str, region: str = "ap-guangzhou"):
        """
        初始化腾讯云 SSL 管理器

        :param secret_id: 腾讯云 SecretId
        :param secret_key: 腾讯云 SecretKey
        :param region: 地域，默认广州
        """
        self.cred = credential.Credential(secret_id, secret_key)
        self.client = ssl_client.SslClient(self.cred, region)

    def get_certificate_detail(self, cert_id: str) -> dict:
        """
        获取证书详情

        :param cert_id: 证书ID
        :return: 包含证书内容的字典 {'cert': '证书内容', 'key': '私钥内容'}
        """
        try:
            req = models.DescribeCertificateDetailRequest()
            params = {
                "CertificateId": cert_id
            }
            req.from_json_string(json.dumps(params))

            resp = self.client.DescribeCertificateDetail(req)
            resp_dict = json.loads(resp.to_json_string())

            return {
                'cert': resp_dict.get('CertificatePublicKey', ''),
                'key': resp_dict.get('CertificatePrivateKey', ''),
                'domain': resp_dict.get('Domain', ''),
                'cert_id': cert_id
            }
        except TencentCloudSDKException as e:
            raise Exception(f"获取腾讯云证书失败: {e}")

    def list_certificates(self) -> list:
        """
        列出所有证书

        :return: 证书列表
        """
        try:
            req = models.DescribeCertificatesRequest()
            resp = self.client.DescribeCertificates(req)
            resp_dict = json.loads(resp.to_json_string())
            return resp_dict.get('Certificates', [])
        except TencentCloudSDKException as e:
            raise Exception(f"获取证书列表失败: {e}")
