import time
from prometheus_client import start_http_server, Gauge
from pynvml import *

def main():

    try:
        nvmlInit()
        device_count = nvmlDeviceGetCount()
        print(f"Found{device_count} GPU(s)")

        gpu_temp = Gauge('gpu_temperature_celsius',
                          'GPU Temperature in Celsius', 
                          ['gpu_id', 'gpu_uuid']
                          )
        
        gpu_memory_total = Gauge('gpu_memory_total_bytes',
                                 'Total GPU Memory in Bytes',
                                    ['gpu_id', 'gpu_uuid']
                                    )
        
        gpu_memory_used = Gauge('gpu_memory_used_bytes',
                                'Used GPU Memory in Bytes',
                                ['gpu_id', 'gpu_uuid']
                                )
        gpu_utilization_gpu = Gauge('gpu_utilization_gpu_percent',
                                    'GPU Utilization in Percent',
                                    ['gpu_id', 'gpu_uuid']
                                    )
        gpu_utilization_memory = Gauge('gpu_utilization_memory_percent',
                                       'GPU Memory Utilization in Percent',
                                       ['gpu_id', 'gpu_uuid']
                                       )
        gpu_power_draw = Gauge('gpu_power_draw_watts',
                               'GPU Power Draw in Watts',
                                 ['gpu_id', 'gpu_uuid']
                                 )
        
        start_http_server(8001)
        print("Prometheus metrics server started on port 8001")

        while True:
            for i in range(device_count):
                handle = nvmlDeviceGetHandleByIndex(i)
                uuid = nvmlDeviceGetUUID(handle).decode('utf-8')
                
                temp = nvmlDeviceGetTemperature(handle, NVML_TEMPERATURE_GPU)
                mem_info = nvmlDeviceGetMemoryInfo(handle)
                utilization = nvmlDeviceGetUtilizationRates(handle)
                power = nvmlDeviceGetPowerUsage(handle) / 1000.0  
                
                gpu_temp.labels(gpu_id=i, gpu_uuid=uuid).set(temp)
                gpu_memory_total.labels(gpu_id=i, gpu_uuid=uuid).set(mem_info.total)
                gpu_memory_used.labels(gpu_id=i, gpu_uuid=uuid).set(mem_info.used)
                gpu_utilization_gpu.labels(gpu_id=i, gpu_uuid=uuid).set(utilization.gpu)
                gpu_utilization_memory.labels(gpu_id=i, gpu_uuid=uuid).set(utilization.memory)
                gpu_power_draw.labels(gpu_id=i, gpu_uuid=uuid).set(power)
                
            time.sleep(10)
    except NVMLError as err:
        print(f"NVML Error: {err}")
    finally:
        nvmlShutdown()

if __name__ == "__main__":
    main()