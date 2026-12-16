#!/bin/bash
cd /home/user/Edi-o-de-v-deo-/edita-ai/v11
for i in $(seq 1 30); do
  t=$(curl -sSL -r 0-300 -o /dev/null -w "%{content_type}" "https://drive.usercontent.google.com/download?id=15v5oLqfOUYx3_w2NUo7-dx-SY-UeQGcE&export=download&confirm=t")
  case "$t" in text/html*) sleep 30;; *) break;; esac
done
echo "liberado na tentativa $i ($t)"
dl(){ curl -sSL -o "$1" -w "$1 %{http_code} %{content_type} %{size_download}\n" "https://drive.usercontent.google.com/download?id=$2&export=download&confirm=t"; }
dl ref/ref.mp4 15v5oLqfOUYx3_w2NUo7-dx-SY-UeQGcE &
dl brutos/7299.mov 149zF28cGA36Va3SGhkrTklELRrw4QeBj & dl brutos/7304.mov 1Vc-4ODEXrAYSfd_OSIzBAt2lbJvkYMVx & dl brutos/7302.mov 1I91xKiwLStG_WbJnfMBrHecke9LW-SxV & dl brutos/7298.mov 16ih3iyGplqfG_c5LVXqwLg_cd_n_-O19 & dl brutos/7307.mov 1JV0XXbtLriI_4Xs-jtHin6tiFG8LmEPo & wait
dl brutos/7311.mov 18biWXozZpsuP_uF9VIsHhzYVEZLw09Uu & dl brutos/7318.mov 1GgHGHyjTD36VWzsVtRtIe5ftDLdJUFsI & dl brutos/7305.mov 1tm2ki6sCwQLhGY13VND-gndC-pDKgUqU & dl brutos/7310.mov 1PaVoLa8c0I6Ha4FQSAnt8nFbf471zNR3 & dl brutos/7308.mov 1heiXId1I22IlX320Ym82b3LqaxenNBf3 & dl brutos/7297.mov 1ko3rM1A6nLLfrfEUgXAz4A-fIbxujE2x & wait
dl brutos/7294.heic 16hdIhtA9kGGydpCaWZPyvUmqxDRSUBba & dl brutos/7315.heic 1ZLTTSXtDxUxqfTmGEeYARSuz6QXNy07F & dl brutos/7316.heic 1y_GJWyYY9hBPEw9-jTtX-RVB1s_4gNsp & dl brutos/7309.heic 1CL1i__raoyhqcS5j4tjSLUBmu3k1mWky & dl brutos/7296.heic 1kQ2slXY5FiBLY0RsjLVJPUOtN1tsEBen & dl brutos/7295.heic 1l-bF8ILeTuyAWLrJaBMeClvfwAvJpedI & dl brutos/7312.heic 1n_O68N87zGUWRJGBlQzc8UC3eUeNx-6R & dl brutos/7314.heic 1gaFsOhSpewl9W2OSq8ORgdJT5Ea1n5zH & dl brutos/7293.heic 1vy_ALCwBahzqG42LYzBgUXc1A6rXXayw & wait
echo FIM
