import re
def example_fun_(a):
    """
    Функция, которая добавляет 5 к переданному числу
    """
    return a + 5
#"Обновляет IP-адрес для указанного Host в SSH конфигурационном файле."""
def update_ssh_hostname(new_ip,config_path=None, target_host=None):

 
    if config_path is None:
        # Автоматически определяем путь для WSL
        config_path = "/mnt/c/Users/zlobin/.ssh/config"
    
    if target_host is None:
        target_host = "yandex-dataproc" 
    
    # Читаем файл
    with open(config_path, 'r') as f:
        content = f.read()

    # Ищем и заменяем HostName для конкретного Host
    pattern = r'(Host\s+' + re.escape(target_host) + r'\s*\n(?:.*\n)*?\s*HostName\s+)\d+\.\d+\.\d+\.\d+'

    # Заменяем IP
    new_content = re.sub(
        pattern, 
        f'\\g<1>{new_ip}', 
        content, 
        flags=re.MULTILINE
    )

    # Записываем обратно, если изменения были
    if content != new_content:
        with open(config_path, 'w') as f:
            f.write(new_content)
        print(f"IP-адрес для {target_host} изменен на {new_ip}")
        return True
    else:
        print(f"Host {target_host} не найден или IP уже {new_ip}")
        return False
 #################################################################
 # Функция вызова YC #
import pexpect
import re

def init_yc_profile(oauth_token: str = "y0__xCg5Zt2GMHdEyCV8rDuFWYEXGuW0TRBQ8-C6wFqytnXgqvR"):
    """
    Автоматическая инициализация YC CLI профиля через интерактив yc init.

    :param oauth_token: OAuth токен Yandex Cloud
    """
    try:
        child = pexpect.spawn("yc init", encoding="utf-8", timeout=30)

        # 1️⃣ Pick desired action
        child.expect(re.compile(r"Please enter your numeric choice:"))
        child.sendline("1")  # Re-initialize default profile

        # 2️⃣ Enter OAuth token
        child.expect(re.compile(r"Please enter OAuth token:"))
        child.sendline(oauth_token)

        # 3️⃣ Select cloud
        child.expect(re.compile(r"Please enter your numeric choice:"))
        child.sendline("1")  # cloud-aszlobin

        # 4️⃣ Choose folder
        child.expect(re.compile(r"Please enter your numeric choice:"))
        child.sendline("1")  # default folder

        # 5️⃣ Configure default Compute zone?
        child.expect(re.compile(r"Do you want to configure a default Compute zone\?"))
        child.sendline("Y")  # yes

        # 6️⃣ Pick default zone
        child.expect(re.compile(r"Please enter your numeric choice:"))
        child.sendline("1")  # ru-central1-a

        # 7️⃣ Дождаться конца процесса
        child.expect(pexpect.EOF)

        print("YC CLI profile успешно инициализирован ✅")
        return True

    except pexpect.TIMEOUT:
        print("Ошибка: процесс yc init превысил время ожидания ⏱")
        return False
    except pexpect.EOF:
        print("Ошибка: неожиданный конец процесса yc init ❌")
        return False
    except Exception as e:
        print(f"Произошла ошибка: {e}")
        return False
##########################################################

import subprocess
import json

def get_master_node_instance_id(cluster_name: str) -> str:
    """
    Получает COMPUTE INSTANCE ID мастер-ноды через JSON вывод yc.

    :param cluster_name: имя кластера
    :return: instance id мастер-ноды или None
    """
    try:
        result = subprocess.run(
            f"yc dataproc cluster list-hosts {cluster_name} --format json",
            shell=True,
            capture_output=True,
            text=True,
            check=True
        )

        hosts = json.loads(result.stdout)

        for host in hosts:
            if host.get("role") == "MASTERNODE":
                return host.get("compute_instance_id")

        print(f"MASTERNODE не найден в кластере {cluster_name}")
        return None

    except subprocess.CalledProcessError as e:
        print(f"Ошибка при выполнении команды: {e}")
        return None
    except json.JSONDecodeError:
        print("Не удалось распарсить JSON вывод yc")
        return None


# Пример использования
#cluster_name = "c9q4ab7f5ltv76ublq1h"
#master_id = get_master_node_instance_id(cluster_name)
#print("MASTERNODE instance ID:", master_id)


def get_instance_public_ip(instance_id: str) -> str | None:
    cmd = [
        "yc", "compute", "instance", "get", instance_id,
        "--format", "json"
    ]

    result = subprocess.run(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True
    )

    data = json.loads(result.stdout)

    # путь до публичного IP
    for iface in data.get("network_interfaces", []):
        nat = iface.get("primary_v4_address", {}).get("one_to_one_nat")
        if nat and "address" in nat:
            return nat["address"]

    return None

## ОБЩАЯ ФУНКЦИЯ ПОДКЛЮЧЕНИЯ

def get_remote_config():
    init_yc_profile()
    cluster_name = "c9q4ab7f5ltv76ublq1h"
    master_id = get_master_node_instance_id(cluster_name)
    print("MASTERNODE instance ID:", master_id)

    ip = get_instance_public_ip(master_id)
    if not ip:
        raise RuntimeError("Не удалось получить публичный IP мастер-ноды")

    update_ssh_hostname(new_ip=ip)
    print("УСПЕХ")
    
# пример вызова 
# from utils import get_remote_config
# get_remote_config()    