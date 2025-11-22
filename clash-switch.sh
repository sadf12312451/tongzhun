#!/bin/bash

# Clash节点快速切换脚本
CLASH_API="http://127.0.0.1:9090"

case "$1" in
    "hk01")
        echo "切换到香港01节点"
        curl -X PUT "$CLASH_API/proxies/🔰国外流量" -d '{"name":"香港01"}' -H "Content-Type: application/json"
        ;;
    "hk02")
        echo "切换到香港02节点"
        curl -X PUT "$CLASH_API/proxies/🔰国外流量" -d '{"name":"香港02"}' -H "Content-Type: application/json"
        ;;
    "sg01")
        echo "切换到新加坡01节点"
        curl -X PUT "$CLASH_API/proxies/🔰国外流量" -d '{"name":"新加坡01"}' -H "Content-Type: application/json"
        ;;
    "jp01")
        echo "切换到日本01节点"
        curl -X PUT "$CLASH_API/proxies/🔰国外流量" -d '{"name":"日本01 解锁Netflix | 迪士尼+"}' -H "Content-Type: application/json"
        ;;
    "us01")
        echo "切换到美国01节点"
        curl -X PUT "$CLASH_API/proxies/🔰国外流量" -d '{"name":"美国01"}' -H "Content-Type: application/json"
        ;;
    "direct")
        echo "切换到直连模式"
        curl -X PUT "$CLASH_API/proxies/🔰国外流量" -d '{"name":"DIRECT"}' -H "Content-Type: application/json"
        ;;
    "status")
        echo "当前节点状态："
        curl -X GET "$CLASH_API/proxies" | python3 -m json.tool
        ;;
    *)
        echo "用法: $0 {hk01|hk02|sg01|jp01|us01|direct|status}"
        echo "可用节点："
        echo "  hk01    - 香港01"
        echo "  hk02    - 香港02"
        echo "  sg01    - 新加坡01"
        echo "  jp01    - 日本01"
        echo "  us01    - 美国01"
        echo "  direct  - 直连模式"
        echo "  status  - 查看状态"
        ;;
esac