#!/usr/bin/env python3
"""
腾讯云 SSL 证书自动同步到宝塔面板
"""
import os
import sys
from dotenv import load_dotenv
from tencent_ssl import TencentSSLManager
from baota_api import BaoTaPanelAPI


def parse_cert_mapping(mapping_str: str) -> dict:
    """
    解析证书域名映射配置

    :param mapping_str: 配置字符串，格式：domain1=cert-id1,domain2=cert-id2
    :return: 映射字典
    """
    if not mapping_str:
        return {}

    mapping = {}
    pairs = mapping_str.split(',')
    for pair in pairs:
        pair = pair.strip()
        if '=' in pair:
            domain, cert_id = pair.split('=', 1)
            mapping[domain.strip()] = cert_id.strip()
    return mapping


def sync_site_certificates(tencent_mgr, baota_api, cert_mapping):
    """
    同步网站证书

    :param tencent_mgr: 腾讯云SSL管理器
    :param baota_api: 宝塔面板API
    :param cert_mapping: 证书映射
    """
    print("\n=== 开始同步网站证书 ===")

    for domain, cert_id in cert_mapping.items():
        print(f"\n处理域名: {domain}")
        print(f"证书ID: {cert_id}")

        try:
            # 从腾讯云获取证书
            cert_data = tencent_mgr.get_certificate_detail(cert_id)
            print(f"✓ 成功获取腾讯云证书")

            # 获取宝塔面板中的网站信息
            site = baota_api.get_site_by_domain(domain)
            if not site:
                print(f"✗ 在宝塔面板中未找到域名: {domain}")
                continue

            site_id = site.get('id')
            print(f"✓ 找到网站ID: {site_id}")

            # 设置SSL证书
            success = baota_api.set_site_ssl(
                site_id,
                cert_data['cert'],
                cert_data['key']
            )

            if success:
                print(f"✓ 成功为 {domain} 设置SSL证书")
            else:
                print(f"✗ 为 {domain} 设置SSL证书失败")

        except Exception as e:
            print(f"✗ 处理 {domain} 时出错: {str(e)}")


def sync_panel_certificate(tencent_mgr, baota_api, cert_id):
    """
    同步面板登录证书

    :param tencent_mgr: 腾讯云SSL管理器
    :param baota_api: 宝塔面板API
    :param cert_id: 证书ID
    """
    print("\n=== 开始同步面板登录证书 ===")
    print(f"证书ID: {cert_id}")

    try:
        # 从腾讯云获取证书
        cert_data = tencent_mgr.get_certificate_detail(cert_id)
        print(f"✓ 成功获取腾讯云证书")

        # 设置面板SSL证书
        success = baota_api.set_panel_ssl(
            cert_data['cert'],
            cert_data['key']
        )

        if success:
            print(f"✓ 成功设置面板登录证书")
        else:
            print(f"✗ 设置面板登录证书失败")

    except Exception as e:
        print(f"✗ 同步面板证书时出错: {str(e)}")


def main():
    """
    主函数
    """
    # 加载环境变量
    load_dotenv()

    # 获取配置
    tencent_secret_id = os.getenv('TENCENT_SECRET_ID')
    tencent_secret_key = os.getenv('TENCENT_SECRET_KEY')
    tencent_region = os.getenv('TENCENT_REGION', 'ap-guangzhou')

    bt_panel_url = os.getenv('BT_PANEL_URL')
    bt_api_key = os.getenv('BT_API_KEY')

    cert_mapping_str = os.getenv('CERT_DOMAIN_MAPPING', '')
    sync_panel = os.getenv('SYNC_PANEL_CERT', 'false').lower() == 'true'
    panel_cert_id = os.getenv('PANEL_CERT_ID', '')

    # 验证必要配置
    if not all([tencent_secret_id, tencent_secret_key, bt_panel_url, bt_api_key]):
        print("错误: 缺少必要的配置信息，请检查 .env 文件")
        sys.exit(1)

    print("腾讯云 SSL 证书自动同步工具")
    print("=" * 50)

    # 初始化管理器
    try:
        tencent_mgr = TencentSSLManager(
            tencent_secret_id,
            tencent_secret_key,
            tencent_region
        )
        baota_api = BaoTaPanelAPI(bt_panel_url, bt_api_key)
        print("✓ 初始化成功")
    except Exception as e:
        print(f"✗ 初始化失败: {str(e)}")
        sys.exit(1)

    # 同步网站证书
    cert_mapping = parse_cert_mapping(cert_mapping_str)
    if cert_mapping:
        sync_site_certificates(tencent_mgr, baota_api, cert_mapping)
    else:
        print("\n未配置网站证书映射，跳过网站证书同步")

    # 同步面板证书
    if sync_panel and panel_cert_id:
        sync_panel_certificate(tencent_mgr, baota_api, panel_cert_id)
    else:
        print("\n未启用面板证书同步或未配置证书ID，跳过面板证书同步")

    print("\n" + "=" * 50)
    print("同步完成！")


if __name__ == '__main__':
    main()
