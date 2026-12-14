"""Fateen | Lotus University student assistant.
Run: streamlit run app.py
Keep chatbot_engine.py and the current isaa.db beside this file.
"""
import base64
import html
import logging
import sqlite3
from contextlib import closing
from io import BytesIO
from pathlib import Path

import streamlit as st
from PIL import Image

# Original retrieval module: no model, threshold, margin or SQL changes.
from chatbot_engine import get_answer

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / 'isaa.db'
LOGGER = logging.getLogger('fateen')

# Cropped from the supplied Fateen screenshot; embedded for easy deployment.
MASCOT_B64 = 'UklGRhZBAABXRUJQVlA4IApBAABw1wCdASpCAV4BPi0UiEMhoSETCcVMGALEsbdwu1h8qh8l+kf1X939G2yP3n+5/3//e+zrsh7A8szmv/b/5H8tPml/rf+3/kvdZ+ff+5+f/0B/q3/wv71/hf2O+M/1e/uJ6jP6X/lP2w933/m/tD7uP7N/p/2Z+An+g/43/qeux7IXoHftT/8PZ2/7P7cfCr/Wv95+4vwQfsh/+ezC/gHT7xS+If4j8kPPH8f+ifu35Rf273J8sfaL/h+hP8b+6P5b+8ftv/hf3W+a/+b4k/Hn/L/xnsEfjf81/v39q/bn+7fuZy6u+/7j/heod7l/UP89/df8d/2v718U/0n/M9Mfs9/0PtN+wP+ef0z/E/lv/Wf/3/+/jb/2/kdelf8j3Av5l/Xf9d/bf8Z/z/7x///tw/t/+z/mv9L+1Xu//SP81/0f8j/rf2m+w3+Vf17/bf3z/R/+n/Rf///u/ez7Jf3E/93um/s//2yYDPMphdsQS5gZHs5fKCvNnKB21Vbg6KKY4+jNkm1JQA90MWjeFJK+L+tG3qRawEB/T8vtmd0Cfv8auQIU3xx9zEV2jaNfvn6YS79qnO8fhy32mDxYLhVsapW1aAnLGzXETN0prQuCrv/pdDw7oIxYG5XHFO2RPvSWnIxS3L4AwsDy5F/nWZ/eNsnVG+/0SmmanRQVCQzmFITjtqf80F9gpRg9ZQ35f3AflFSIa84J//Raghdsdu/LhFm7+nRBrlbsKarhViQ9vnMXU8s+lHscq+z+fxvw2beOtzpIdyQ02Eap8jFOB2mZ4NPTqqR+WysM4fclavZW2Ia+NF/ObYugm7Idbi0kFdxBggEhrItdZrv1mFHPv6l5ifnS+hMmgKreI0LL2e25SKVjBpIeryslSDimcxPdKOjB25t7SPI6Kip3cKjXKKpcXEkKxVKDPaKgfwt141+pQNPX00MF53Epwzswz6QZl2583HM40IxSVtiGvipdVaqQVkqqqZxd53Wzm/yJA/VsHLF49eQjDAithfwLYAoCRRzVcc5dqaQ/Q4/Q+5ouFNYJWNFmymwV5W4OiotZEWGjoa80rMkiKRq9YvLNbAvX0RBfwMszuUdRr6WjORj7zWPdf6hZm/iiCbrlbHwy1vMdTj0L4EqyczFHUrNbwsJHkdFEeALSmm02X4RPNrYPIGSmb35boYQ0tEEUAPC0Zg9njPBjd/9smlZdNle8gxEldc1k0j2IxMroQl3DGLLO65miKZ2J41mP9/kGNM736kXTc7fwQ18ancCK4qQy1oIerg1vOKO+ZAUJn99tcmFlzNlp779eY3vi1Gjva0EKMfvCGEBZd+7DRGko8b26+UJYsYw72LLMGHlkO2s8NgttvG4E2JLcbOv08Rx+OipEc10rtRCOjhOP69El1uJkxXgKOR/lHYcfERlE8YztMTgm7DeQWfKN6zQ8Hygw5U/TiGwT08gINnbR3XYtks2WLoQcFMWSNq4yuLAC72ZBg2JUQidbTHdHXpUcEnVTm750/pkA4WzBJN4Jpcr8ufPPr26NK8UyC9eF41dMtOcKgtV2Lz5MHahwGS/4OuE6wmxqlbYX2vusyswGTAYxr44XGgtwzTqHcnOWLBP1vPkGYjlgfR9woEdlW6/DoIKugcvo8s581RgIv8XzBkMkn1aRkKVG66Rs7vWkeRvTEWSbRn+aSpfEoOJ9dLBEvxZ9zwToXDfm0Th2YIQK9RbZtjmKXqvv2nSeJYCOfNU6/BEjBVtZupsNb88F+1gdSdWEzJupUQo8gUWW/WGv/SB7SVnDZDzbZiInnh6XiDNC+p8XFTMamfUb7bZ7X8g6GNAhvTHZaRg6T+vVUy8+ixvw0yRR5HRQ14v+6I0Tb6zBeykIBD5ahchTwVrkH52igS9Mf1XP3W3DjOWg4KPqy8uwbEqIUeRuwNxAwCFqofrg46GvjNzI4QKhbeTwWn7p6l8itH9GrfI23A8Nc0CugZbLjiGvjVK2qsvTtbJFqr/+MEhJNy8+pmvINE1pxVdN5y33h3jUGuzw31s1qk1s+2Qy6WapW2Ia+JAapivqbd41lhzfZLETOjFyT84+8RDc/27GfJ+GBBGJ1QBnTqhziokdwu1KNfGqVthdaWy7UKwcRKz5gIpJvFz7ULzCMrMeNZe+NuHTm6/T+SOz7IkGJ4VAA6JfnoP4mquMHJxdulpvX47StsQ18an9kstOzpYPJCn7+E4x/BFkNjrra2g9Wtqw9tJ8DfJEVZd5/uWwpPJ6/mf5SZ6xgzr5fdegYBGE0jyOipC7UMLgw+/xdTC0PKpCsFwZyrw6rJEVIg8AAP7/qDisldRDk/+hYiZ/9NdJK1Y6/03mvRHim6PrlSR3fdaM4TIycRI+UTwLN1WxMQEOh/ByGzjHVN8hif/mIo/kucBRcwpvSfnex7sEhbdAalkc2/C127Nii9USP/1rc1vL/auvCilJKO7iI9Ca9d9RN0kGXsr27Bv+aBDyQ+RWvSjam2SMFNixIOE9Q2quL9+sTrwzhLvwxwrzASsCqho97lmqjRgHZcjKqVag7WGBFXLpzL5zV1nx3j8okdXr4xLYirqubIx8V+xif2TBvPyP1NbdHcjP2T28ZFamO9Su0gYG2lg/21ii9mVAKmAo6qKmsp5HnX7IGBvgcQkPG8OKAmxcj8jK7yrJ7bs4KzzFyC9V2l8P7i8/ZDw53pYXmhcyev0dHm2Z+r0xC93UaS4eU/FLNwgmtWXBvlsbhRZaGzVMaInd1d9kbwUqv0vst2cwEnXxJ1/GkcJ9/cOrjFCGXH2h+cl56hb95a/mSlrZ1GiqamD4n8SuBPQYKntw4r6r6VqBHTers38IoExk5/e7EpLa1XYFBsHmlRTU7M7fYUVlRv5M+YDKAYftIvYmkTgfZ/o7EfW4Wopqd45ghIykwfXytwmk647+aSV24cTrcSC1tz5iMkiXduJKpfQw7AkbGn54Py14YaRTQt7GCGvGSNWsJiFIhttN5Vw3CWF3Uu4nk6JGSWTgOB1RaqFIpV9T4XDRZ9HiJGF+qB+0mQojfWOf9h+VJBXtbZTeeYTDuIgVBIXRdj8Xz7WOlixANG4VFJOjgikBFLs5dKyQFyDmqpyopThkTqEV8idNWjRQ+/OrEpWTWR+6gnEJ9O8MVD+Gw00gvj5/TPuV43lKNaXCk5LwCjsj4sUS/4rfZGdIm/VnuIQuCnMZOGM3OU8SFTanff0OaaT51EXIgjkeeEA7R/DwLBep/fRy9Y29eaI7BQMlKEs7FWXGEpOzbhgbKRqAmASFfefxsJwGA/z2syBeafuocfxgZTU+WHr0VKpSFjlqmeEd9lT4KXuaPjGyvqghYdk/08ofSVWDQXw8TK5eWA/ZqUixbALS64mj9ek11VWQI23P5HMHcT/QRmoCLLuKWgnEVArIy6u1GaWHz6OwePm7415BoMFe8AblHxLDz6Vya7y+t9AISBf48iAj7f8bv0Pie29JtAsoa7DZyYnv1QzRr+z9HbWepWX+aFIUmaPHisiNIMvN30sTRZ/YffA/+mRUt3cXEA24uzdqPOC0pAiYKXlsU7PkQG2Z4VzN7xzTC8CzGahegN4AjMQhCUzBN7tDmYuMdGzs4AoTN6RJV4Qk01ev9kuR7EOiPuVCcnm+ii15gmESsi5QVgQIRX48fCCX3KYUTIJh8EZUiFG07gbGMsp8S1cC11N1FA2Wh9rK+ZiZ+bQCQFcPj7TB270vKCFhnhRry5Czzdt3udMQ43aG1h8J3SS1y/8nH0W8pkuR2jOpWG6jH30qlbUUS0hEZjs/OuPopXCIhfluWSn8950lOHKImOK47tftg16DVpt/4J8cg0CW2qdh7VuIsO2/UFgvDi62MlnfoiwFGeJOD53yV9Ui9yxYUNGlkxoPxaDzdfHKrgw4uy89pRaWMxKaJmUbkBXHqTKkdkyMTMZBHDQMwun5FnprcpACRPP2HTnFfNiX46iE8tNEyDHGorF2N1Z5qoVI/z3ZcMl+cVKh6DsWTQWehEkV3RuZ16wTjuaEyC1lbv6DeenSQR1R/YgYsMgLoexwdkfIbkL+fayVShq4/s63OJ3ah0wHoWQJzS+/xqssH3gH59/TWcqyjqKTaoANzIb4VUzYNgWOOxqKOOXulGn9kkilwTsUkqbte4Byr6V/gED1K4ohlhyFNfg/50Mtn8mb9UkRfG/SVv1f+LUJGugYGHQrmD314qjRU5Td3/g77nbSN/VT7zynqDn2RLK7hX2lAeL7VdEGUOpe0kcDLXQoIhK9ZhBnJFqSDAqE5c8fUSXexKFrnv3t6XpW5MwKOr4cjrJNlHgqHNUU+sC+i+03X2nO/tWNiPq2SF2latLCayqW9a0n5D7PcB3VTmDWpcCqItckToszhT6P/LQfxOSH4tAFowkevz59dXfhg9VGRFba55zHgRxoJrgKhSr7G5JreyszPxa/0ocP8mriymSkwwXJ7yZidqIoKU67lvG1bRqbl8fyyEJVBo/s9LNA7EeTCyYoXsGscQwUQbYWbyz9hX7as3fUy7CCvQG7NX810FlyTD5tb7TVUMsGSyNqskg90aUohiPUxAeKjBtezOzRgmE8YlE8l4s2A3wd7Nf5/LvwEi9PRvJ1x5B0G0ljethgR/0/Gln0guGN71UcLsO+77Z5ur4tiT3yh2CwClu+fJF/lQpCj8X+zUu/4TSRFeWaUJl+fUHYNep0YHJWqbal49TUgCUy4dbLYK500GsHY/X+q1/SkxA1Kl6gYespzLSlpIESk39mrx8eiOKgn50sZe8C1gtjJVf2rVjzjz63VzP9ufb2NdbaPwoycKxyuEfl37pI98f9mFd6NsGPJ5qTjo33LvRyDaW+28g7xMps2+c9+dzFTUXyLAewQCCGyqL+HeOOlwdE7jpk8os2SKnunrZQOTxe1G0OpixuzVqLIS/4rIT3J2J58VfEnRXjnRr0gNkUjSd86MZ8WYbvq8FAXBgmwcD5GpKxQyQiCHVSaJO0vkIKbsCDorX+zer69mN1cNEpmcfuMdCx9CbwXPox8KLaQWtqo15DXnInNVjjEKCRhUVC3TPGGjgh5tuJy/uPieJ9954S4LE5YeYuUqZyybKzOABVlnoka7f8/FYx7CqKdgYb4ff5MaOKK2ZvHe1R+dVsSWE5RTSgXxy/Kv9AL+qbkmDuNo0AtCgZo9QK3ZT7EovpKMKv8/a5dywqAYtz56AbVc8fxXIjroCWSMzbQA/JDjFeCZNCWun+prof01he5zTB3nSDMTtG6s/nZJgZD4/QIsHcjr3eF3a/QMDv/3NBtczvqJw3vRRQ1p5P1K+FXv//PCheouj1d2Q3HRALFsVTj8lhIDMr731YFxpjH6OLOcCemDJ4p503ZX/N8jt6TGDg21iu+6hFt3vYAnD3EgpQx+WV4gkR4ACi/APVtj+ID+QRq7xNtGYNxi3BSNM6vGus03a0Rzdlt4KChqOiNemfrGTViLaKW+NHvJroz+LtD9QjppB9bPxwfufQWVZXsMJ3bas2N5BHgM9vyNVp9zSwlH+ioTGInSCP8VOs8F+rMxG4FNZrjruic3fXPNg5E+ib5fQN/zIjTbGtQ3TptpBYsKj36WEgMhDbYgOufPSsjY5GvGY9Ls6NwjWkI/yOTd1FfGAFm6RGhsgKxJn/zshMmPyan+8THBp/kYfxa1x1xvivQWm4GL05xo2F2VLNSIz/FHQmk9xF19sDCEeC+byOehpLLfQEfstGdOGtJhdkmXKc9OmA1DKlnM1rZSHPNU1RwMDr6KZI5Lfr3k2Vv9IijAtHLUorAdGPxBVx6FsG8Cn6NbD8bi6WezUOwP2n1xOD+WBXdf9+BcnGuerfH9V2BGL5l+K4ZCiAWNwUTcAPzqyCG7Lmn5GOOzcp4XmyURXQgOXCUH+GKWFC7PT1SWw+YpwpalVj8cdQ0bMtNSsCx2uXqQuTSjILv7KmfqvIkpQ13isbV/Eu9+SF5s4NuLsme9yZlA2ZPGT8UIp00pLfaNTrlgFtP8yvwJZdWR/gmwPwmz+8DRBOS28tACSu58jRRlm3C4MlQCt863RGXAyvTEHXkJpcy5ZoFPQhLxA7AgPidTjZLAdME5Y/QVQH1R+IKkPFmO7oAjgE29CpvFEo1ucNdI4QmPmwKHVhoOHdxMXCHqbPN3SxBWDTqDVwoP9AMQk0hUJ4mI8Do5V7L9uuRFn5TMinYyduNcFlx4hCFE8jM1z/CzwHyo36k9VsFeVkke+ddAM6XMlv+EDreT7yXWD3bHbfmZn+p1PhRvv2A4Klr/bYWTXfjGlDODUy3K+Cxt6E3rdX1wlSUjUIu+5noewnnXFfFpy/Vw6Mhn3N462Rdjpqrac9eeOHvypjcsnvV3p36gkocX8qL5N8uHAtMOfMt8rNqIkMn8QoTd8TfoqN5DDbGK/lsQEuHw3a8dcy65ptfjNJbqO8KQ/ftIg7IWv0iegof9QOQiMQJW5wKDUkdZRHlGT4I/EMUwSjrdwEOS5EolwwIl66vRNMBve62yf4aMS72zxI4e/LHHjI1w98fYvbGWqpaVwJk/6QqWmzrSiGwkaxRgpMw+ESC+03vO2RC1e7pTv+pnLYm0c+UT8kIV+caoT9NSiQvkgqHaE+r73HLFME2FGi0547TPQc8zlaR6LunDpXK3nvdxPcZCLaMuLobgH2ymgKJ6YLc0K1mHrEWaiCdQH2FidqPYzJ0jFUIatoE4x/Jlc7ZjJlr/Ilaz4OPKy4evIThWOY8zEVuil+0D+7DsYgCgRpW2mmUn/a8BA0mmLJy/C+3zkIluhgKrwpKVZNvFAwWyt4YJtrhMXAr/Q9cIk2AvMIIgKetO5OYnh5ctLGJWA/b3keC1qpqF/iWJ8rV1gy/nBMtgv3xOIdrqS9jUYcc1/HMYAGX60aU8ilIxqAsI8tAiXAf8Qsvsce3OfqGb1xLKPehpm9Cl9IIa6rB7cihiD/6UTJ6NjueOOeapRaSRZzwQ7ERcbJueXNsBrabIXpLXPRX4oBXInYxomCT0bNCHlPdynKouyh+rrgcO/3WIUFc3nOpTwgrWeX9ZU4Fz396teWmJFvl5+2YaR1Js87Jy32MRTCZ4apqD+GEv3VHh4TqSZcNq1EWnzswm8mwV1jZjgRxbSGjsbTKgsGzlXIscBATsll98BthkQASy9W3fLQSFJEktq9Wy2o6R/YePl+6H337JOP1Tne/IUGOJwelqOG6hcq2yxHauum0G/XK8D+ftEv2wh1UX1+WEH8ekmaUTqOPXfaojym9dI6czTE/p0iQ+9jC0W5/+m0pEbAdvuj6s1UKFZ0jYlBCSS2Gf2LA+hCda/IPac0CoZcHhUOJykZAFkrqYLt7wtflUzmyWy6yQ51Rfhys0fXHVKbAbB5cH4JbEk7SK/lFYwV5zW+Kklj5/Ndc48nsXf0dr5xLCBFpfBA/ZQwf5iRORBlf9VSVMELyoQdpSZQLvbrk+qfbPtjwDGGos4k7L5+oilA/cxzPmcpGdD2iGh7/U2ClcMwapD4fctobumpGqVKFlESYAg7Hrzrr0Nx52fNyHDq73Yk6ypS/64GQEy+Kr9O6KjCKDUW7jtGgIedxCmP2qWPPzAg7z2+LcP5Y53qPr6FIXEweCB2rDbH/ZGR2YQ4OtOe9xXYNRPubSJaL/6wHJ9GQRCEfWEizx5oT6Sj7Zrrau6YypZEWKxXfL45u97kkUOGobPcPIogXAfFwcfBGoe1iDVDSPUumoT/8P3sQ704FAtFBscRMe87y5C1sPFIzM1csQjVQxF97LT/o/hm9lyuHfP/qKWhvPSt+q+AOHgbfjbwfD0UHoX8GOVOJawpM3dN7upxoTcILFYJC4MxvC51X32eXEBPxbefKpLzhymyduke6UIlo26U37kgGyF3nd9EdJGAILSQxWyY9wsn0DVvJamw9C/oq5U1rKrSLyS3j0/VzB15+KnDSAeFWhpiAcC+xRx/ibxAb5Qyn17/JwPFbhMAt1YznBBbD208kRA2Z9WfCCS3ZUkey4tIFNsq+Air4b7f58yvKYbMbS1TKe9TbssJ7NFy7mh9LWessV24FytyEjD+T8He4+qVS07FNgcvEXrcNcypdcx4NajXg3I+Aw/iQOp8U6G+rydH+7O1Zfbzx8R5Pn8NuQ0Vxalxk+9lCv0PMMxLQaHvfcCEdXkCfjubc/twipgm9PRrVdhX1NPEq+3ZAn+ubIK6Onfg1mBfL/yETMNFQNAbG4/eDuR1UpMANXU+ehXF3Xnyu5k+/hh0DrndAjUbKwf3x7jZOUsUMMmRQPTek0eEqmEGKCH7hD/wN1ZPxdylt0ITyn43n5WbmsjVW0MWLj6QaJD3VM8wNIPXD+cHVqBWKyVlEeOX56Fdq1LWtAc42tfYOsTxUNwrTCbeLx7kpQ8gXClaxEy7PtO0z2Vz4Ry1DbbDfNFOdwzzqKBiik4I59Z5EXnGEROnLQwCCtu+65+LE1s98U2So2tgJjgXLNaoNseUF59XBW03X3TLI4uiOr8yt7bu/VqEBU9xER+QEcdF2tkA7n7xlbA9/LqmI9DIpu4WE2aUhumWEcG26z9k07wWCzDUky++0dwwIQNQ+63j3LUx+MP+SmqfQe8Zzq0OUeJUNiyOoXdhlzDDt/0LvUFfq5j60E6Ofmz0PAQUrFOgl/OVFG4g/4ipDIsa/df3zZirGAfyuJH1XXyMlwExX2pcIxjskA3CPJD+Wfv9Iv9IE/uJFJntI14iH3ANPUi5yUT9vDCuzC16PkOC0kLrFVWR0B0qiN8Bh3+venRjUegFla0LBuloxLsusDSfWULUqSlTAY3ES9i8ywb31QBIOw7tsg16mcrd2feODRwuEGfENbbUEis/ehtscU1wmm9xILp3vASdZIknQm4T2JPcLQUfJTN/FMSajCwhq/NDaJSpl8Qg3+bAgOim0AEBT2u7reVyToegQ/C9X0Sfwur7a+eayqzAvlWJW88oNkC+I6iT4SU/7Qrgut5Q6xSFRzSgYmo7pAOBcv/9HK1BxysaC04PEeCSLfUV1Ye42yoeX9U/Fbtkqe/fshIdGsEsnsZMVG5G29Lz2l06+9foow5rP/Pqg5SvcNDgLF/9uDcxGwGEiuTlR4WFEiksFGPh1Epwhxr2L32Giag8XkSHmats7Gp0dy5GdNsP9d3CriLNi5/qXUJ75N8VzpIBn7zKD5VD17jrVR4lCbViXEA/1ZIEEgRjUTFJrbJvzXfHKx6U3gjtoksN5/uBiYYYD9Bh0TL9Rm7uy40v7UTIek13xu54H4En29hIQ1NjvBQUg0u81HGIx4GXtGK0qz2VLgY3/LZTOfh7BFDnFoQqpU7vY8e9ukgM0DXRSDJudR6mPJfgYs4arRiQlcP/XcrxmEIgVFwFpx0dkHyzppg1zl+n5ul7LhydR3BcVoRA6pEPzr0KIA4KRjLzRA3+Ryf1A43/olD84Y4H1J43+xbFQsD3YljgyFuXwOqYILjLICQEugDzLoe+b0+BC2TkB/gQ7gv9rkrOeWi3qTCciWvWcQGCy/OcrqReO9lpQ+tI787nxeFtowMXpAtBcDPgo8kejequAFqutwE7H8T8bTGSEBvvURhAINTIC5vAVJgK5NMT8eitRYWtNFY1ozfj9gwxdnoiX+rZ5dHnsXLeESaq6wRbxJshDS0PGJPm/r/rI6o/T4XyXN2JMhdZiLx0YPrBuVdFIPewbgOYLry8bKPlYPmQs9WhPH/DkeOl+ubCgBIdbvp+BOk8ZHa359osnJyjAG/AAKhKsLDMKvC46XWJE7UGVPr/UPxuqGT6WeCm8Z8mBrP1nLQV4Xj8Xme4PKFJHM8BevPiO3uZ058mafbaP15hDEpYsvJN7du0FAsrUx7SsCX4gt/FUalvdVIR0XCAtPuwk8rDRzam77sIR4tVMi6RlFop0ixD2NaYpWTHsMiCez72Wk8yS+6vB0/CqLGduvkpX06jopi50yQSAPqng11Vvne0LV4T3lr6H8mVGV8MAh7q5UaqY5br9jdLgVo5fueK92/ptKrOb2+e+l0e/tpIvqRPGNiF6sHCV5FqEy+NXhuhXOlvGNvA9vHrKHE1nQx1KU+jzVQC6GUt/25D63TbXMgKT2QOCpCOZ+pKZw6V+D3lwtar55MJ+fHd5WSIwj4rA8xq6f1LfKzArlr8svWCq0zrgW5OdUooTyOI3wb2l+VwzkPrI0KhrrO5N5SugoJCV1NOqVEQkmWyWZ56asxnAllgySAIliDOaADVms4WM7vPNbXxJzA5vYjiH99VK0khfzH7ng5SGXE+SN8L4CK2HCrTgw+z45et6/+QH5ImbDlaZ78rLwGHuEcVll4DeCGhHv2c1oSaXr3/W2jwzh1oFuV0RR0yrxd7lxgZCnbntJtddCcth7T3HO+B33sNAHTmKx5pQaS3+DnT2UT6zAP1QrqWUxFNUoH/gl2mQ72ea5bWc9wcZF+oU8EkLVX90R+atgtsQn6Haxdyu35AP/QCgV7s9cqxhQppdF69SKTecAst52Gwvw0iU8lxWfYq3Mcg2QhzGYPnR+oG8+yw/wOKbzsAMXQ7gB9lI7TxoZIQBTHwzCyDY56gwWBGFxmjmxb/wimBYOfEnFneVlrnmxpB1stlquyh8m9dRbMJcsF9M8s2JwR5VRmG3IqBkK9U9K0Ya3fTI990fKh1V2N8qxuU2UC7aVrMDaE0jAu1OxKvceDlzrmV26gXf99WI8tYEOpr6JGisLczEEJr3z9aXr+MghJ8Vsr3JSzNLpLzDisTdYwFLwClyVcmO8q1BdQ62rha9QTIb38yAe1wUZeUTA10lnPvS1edxMTnldjZ4/IcdioAD6tAm3GZfWe2Ojlw8xS+oIIWnXrcbcRPjotEM3oE+QDJMrp9WDOgxkHLhAhgVITYGC9wBbCv/S3Hk5ws5qfBuy6gTQagZc/WfYqVDGPqY3KKUmPtSHHWVTaJuh5/ybFqF+ufdmRoNkkVkfrujTcim7QMNgOjnL5vW+hk7OZfLIpZuzgEh1uez8gyBY4ZVO3ym+ojkGfcUxHm7J82WLzYEYzzR/cUJWmYCQgWIXaNXBSNzUNEZNqYxd0uec3IzpBldMnREe/WgOnavABIz2NIdw/fdjQoGp3T50oZNjsurKIQy8KCxIyfiKDSCherA1dg+/zEC8/mX1Wr//l5KIQQ0UBCdMb410IqZhK1DBmhd+dCeqkdABkX+TJniOeQk7S+4VohRwbpjsVde4XYoPEjlCv3lGINZmD1Ny/GPJLGeqPu6tV79hffS/SQnrumUig7TNBu12uX9a9WT8tkgxbvNf0xlyZSuyePgpgQt2GFiIqaNWlGyt600FQLdiUis2eDRjsblzYcHMi0/PkoU33putcBkOoS+WFggBThZ71Cgt3plD901if8zW9550NTKfDeEde0yiZjaZSzsrwfFOMLm6uWvJfNm75023+Mgldro4RmubiDP4bZ8R53tiuu6yyjuEX2pwFohdiP/Hcmn1rFw+5TlUJmRWXb15kvlU90blN3Rbu+HaZVdnbOPXffxCMd80mstc8MuAXlH5K1Z8LohXvU3JPGyijR/g+SQqTT6pHZbZecB6ZRK8bYGbaA3DPsSuXVZ2jY1eXO4H14e4fpMDwMklCyZ+KXGnzYrSq1O745DT0eLPhc1UtLqn2WE5L4KELtJ1Q1h6lxhsdvH6I8mDhvFGPE/b99O8M09p9s3eM4121D8dlYqArsCcduEh7Ft3RZuMReeld4tJErRjWNG/L9g5JRh9yhZIrjGFHhTlHxY7RxaXziZoC7Ecqxvt9JPRswuODpKln/m+0X6x6G0ir/GX9+tG4YYqV4qGPxisiga+fkmaK2oY7gs4HEILhaD7O12bcWvizLSs3jCeet2iIphRtPmIY64puiLASvni+XySJNGlqwu9fXDgP8aNN7mop+HFqtReA0NOE0X54PK7fHDyAgW2BRDvDQvzIIJo7Cy3hfhTxoAU9tlL2Nv4nEFHP9NqObz9naWejxRaKRkwyC+kVTN7yg/7aOEPJqNnbyjJYkChRHa1alUU2Rj6uFLZZEF1Eb6vZt2LFpyCQMRELjvf0TF3pwkWmOxH+Z5vWJ2a8noHas6zgxpzzhuGrlje5LO3A+z4saYiSLBbGRySPJivh2u7QHBPFzFz8U1BViuiYOjdjuyoskotvXZ3+ZFwtfmwf8QwdmjYmX27VMNIcnvWhUaAMG3JZKs9LeRligl6KGjA1IM9ve/859LKD9mU71sHXWSORwsDtkL7AOlP4L6UNLEAVzypOFgUndKT0HshNWgRIi5aQSmor5xekL3T+ihR+xVZ+tgx9Mi1a9VakbA4ihCvYHHQGzqfe6zCWGs9WJRURl9uRaPEOniZoz7hVJ3DyjaMXZgUcCJHTNiV7EgRlnbAbZscIjcDbnKis+oCEgB4jmaTuWd28zCwaZSlzijBlM/EMRQiblghgHMocEi9cSGA/6ZKjibHWlKlCdoLs4sekz25Z+8SNbT2JJ2l/DRrkxtF8nE0Tft7ZQzDHblAIcf19nQWS6JO+uCXb6tilqneGqmseqfIYpSjZzRkIUL9vh4yxzP1BApvmUNr59u2Cs5PVryTGMqEJqQykatTQl/cldksfbU3X7TSwpC1QWVtj86j30D+IwyuxI6me+q8qIkcDMREcLdrBcQh0mTLjOgWPrk8K8NBtSl7H4NCDfK17Klbt+w4zjLoodJIcONX1/+IrJhaqdc0zmh+0amdrjI2CjSwKbPGWGrXQsjiTuZZONShuqW8Mz5+Rosm0jASffM/Fc+r5T7rwS1KAJbzq7HTORsS5jWWOUyylf9+orEyqte1YNuZIyFAIdPXmn08VDCXt0eHZe7/FYsTLLjB1ouCZYW/1GxRzzjvtcsR4gFayLR4OZc1CNv6LSeu8fsEuJx63iYiLltyRjLGqy5dU4Fy9d+z2ImuNNT4WJvIcOgknmHxMxWrkFDvFa/pZbaKOM6OJypeeqb/BOumIrXyTOR9Ez5BC/te3gSKTkPWv8gu8rLhsR9ZUzAKtDajUCWbBJEScRPB//drjBxpaIlowraBokUE53W4iKyb2h+kd4H5Jcrn17F4a9bJTHjAvRH8h6JDKvkIGosU/W08R+dwG7wVHOhXpPAPMYXzgR16Xv0jl4pCdAQ+i3EfX2/HAQgbdsSubk16SFpcnBvDn/0or/25vrVtIRa2iSGt5LcS5pPww+8pkeNQd+UO0/mzcNP4X9Cts2s50rjMZNXIs6e1xosy5zCN5Gg3EkCofcHXqExZMoidxnfBnIJNFByFf4qzyYMrMt/XY8rvGS7j7/6KpM5wbvWJnICMUyBtlV1SehtrQln3j1nULnKeLZBYS6wTKaYEDSqd2MKpykTDFZisDT+ysohNWZQRESX56JESJnwToh0cpum6REHcB/uRXR7cDTrsVvYsXzMMyPHaxquCqOg4v5A4ghylVWKbvBKffpFyMojfPjB70EmFcfVRMBK5w2D9WtE7ToAWAJ9TU2QmD3dMKGbCXpSQ/griNkZ2XutKOP+hLy45tb0BbGRgMHEIaXEddxRtYS1O22NLKnmGba7UT9hFJGnZt0MrshrVkdEbJdLfR84gEC7AqQXau1nvbCkvaof/WqrcRBnJSdWYc9jTa8G6NhhhMM3GDtkd8Ni6W6zFypqTtZo/+tJG9DWC9Ay9BGUl3haptw/OSoGjrllFJ4uwoxLVx/b30fCFQr0YDiKvVKqrRyabfluaTC4rjAajByIj7sukKIlGv6Okwt/ikMUaqSYcKLPTSRzJBZdmvZNFcKjzwNDhT7fjKXloh/yAYANGVn+fZY4ftcjCBcn36qMJhmPuYG2gALB31cZSV1NUyc6XmBvVhBTWdWZT3pAOv8nuFgqz6n3k78U/c3qRX5HT0ATvB54cab5zL1rIcWwQRCsHe8AiZtm8ipsYKEvQY9uUE4L0gJi/INwjkjuT46E5iV0nPFnakc1iHmNlqLDKNUrZkmwD+lfpnJV71cYfHroCmRjeR+YhF16LVEyv2SyGgZsmI/C/C9556Ju+UUwHJVRX1IoRHCqFS02uxsIMg2t5QcKneVUlsgoO7DRU+kwt2tN/J/zEbmQizpgeHMkBV1Y25z21eCWn3E5sl+C+nvbHS/EyP8WdDL7bKoJ/We0tlnqmx9WN2u9X/bmxIL4q9v9XD9nhO7bMEQlbRMf8Dkr4/4Ud6UDYybNK5PDp0cLhvptnH+h0WT8LVnnvS8JYRHbbpHkYPDW5iEYMEU43wTOl2RIbvL65655tuOJZIkVmDWKa/JcVcv+LjrHuhZWCHzlX2T3ab9LaPMOi0IeKJ8SqrPgdmBxKgerjiNeXl+s8Ri3tAjzC66WBqxdI0k3dqUz4Aj/4k+yVxGjyZxHkrMLJRzIGOMrbnBHk+uvUeYNbvRYrOvNpoztd65b+A7mwexfJtWJ69UQEvfRSXXju7g2Md0YgDQ83NTc7L+Kkx7Xdhhq0EdJhX0Wkrh+Xm5uzj/4R8VjEaxq/1NLL4DMTyfoQ8A7pMf5lzY60v2UCgX6rGMx3omR4gV1GpqFDvK4QDl/0xerpGOVARSwowS63gYJ/4z+5PWsy1TKluJBDk19LeeJ50L2DFG0SkBZcUHQN1soSkrYS8qDiL5MJDVmKAn3smYGWLJq0rQdF8dGTkK7wof7IObSOlidrm6JuRosctxKLgjZDMPbN4eUA5evEHzXGSrVrhGCVmY1/O1bjyRJt/Jn4xl326gARpylHMO9D6phOsXiJvfmEGenFnBU0gdFEkvpdvjU1k2wSKSX4o9KULn2eq2HklPa+Puo0JYS2/f05tn1FM/HARc/8ER/uEa3VzAxAvCuPqn/ECulIme5XQ8fED9NVI3iVXU6vYuqxh6YCe5109Uiv6NJllFD/nXWQ3+eNv4ZWZtNOx0C49jSlIKarSFAQ2Up4Ft67VlKQ/2XVHcW9hlvDzxaTdkHdJI8azxCdvWhKmu1GGfBN4T44Rryvs80a9ois29bbHApHs5KesVw1zyvti3V08qnXga7u5jHvOLrt92FQlFqyngM5z9PcJS3YZSRlwUPivese/8NuTO1WbjkxHs0dkRcuZ/zjJ9yZzRPyUPeHlzADbSyTNrriOFl+u0cG88f9/8jahqxYgBkCRxtQyvCtwNEYJfi/0Xf0fGYTHOJ06smgLwumq5CYci0lsUtBNL/AXI/CnxC1LTxTrHoP/dn8n/uY1wI3Lvxwp5rG4MFEdkydoWHx96L9TlPko54PL0mIa+yzVkosk7fnqmk6nKKF6EMWRFSFf4QiV3i8vOlFPLI0cHOU2yOTwDbDT0MQN85nw4vfWuwOsL2PywbykLIqDgw9a41T8OgklajBcVRHed03Rrg1/c79STAbJYIzQ1PHdkzlCAiXc3MbGPR7FBAxRqAbY7zgyGJ8+jfn3ljqg2Vn5xVTAso6tZ9Aekb/GN89eqD4mVZd0t4jDogq87Qeg0iH9ZXZHpzcYq+T6oliDzpvZ+oifjCxU5j/DIk6SpR5xJOwMmIJ4rWi6KyogRTnvaF1HdxZ/drJjIsbCIrcXNwYC7IdFxasYJKyzxZ8v6hOxFJ0LHGegWJ/pzR+PNcS4YYKKJyMNHehdHgv7cfUdwI643T5H5ivPz2mk5RU0ca+R0yIDjmP8kte+lkz1aBMPpKch0aCmqo1tH5FtKdFN7251rJo/8WvyYb5asV8912mGomJXzgeq17FkbrI2dzR9Ou3SJsXQn768iOHKNXxapyT9i34+MEKVl/Vb7+FDdPsp5dLOlfcdNU38H5G+R3LHBXh5raspBHbCdh8uYbnsalNM3F1T/YuscpJs5/0guei9tUCFxTt5xj/xT5WqPzA1HsnpFZK3Vo3LeG00oqRh/IXKyIcjGDntqrsVoKElYceKKxz/bAwXjP/EJNQXdqJcWaVjaw8hN37w02sYaqlKv2KlthYSKCggATbY/+PYRVXi5zGHNJZjXrz567neruys9RdzdBz9ICpwokHFDIYUCHpV8/rWpe4oo4kq/HXVSA7/ZcaNFKYWXjSKD9ne8RM640WCYALIjxlap/aC0tMFrEb//lWi2/yauu/fMNVbM37S1JzejwDMIfz+QfXP3DSaXTclHfr/rn6zaQMbKvOY1VTdqH9l1SpJDMdefkr81CZ9YgaEbAsc0KZ6nsMQ5ibSB2Q/ToFSeF2InKZBOtn32T4JloR8fk7DmW6vWhKfhNGG/iAt7DYA5y4xFtqwcQV9arIzuXpxPxuJafdl3pnZlwNh4zb9ZpHIqcN1s3PP0j3lf3HaNKzTy+IBZCdtqORwh+BEXFgG+OPE5SatPutoPI0IT2RGY9PceQL0IyPRmql2W8KKANHQqb8t6z7BEVPJpS4AA1+UyXZKPoof6HUsgXfi7Vbrxb630ulyiloluS1ISCGQM4/9nhTbfx+p+tSHywRxfkaJjADkQJEjzcBRRDok2VLDviF+/1Aj19JhdiNvTENzrJlrrLs1MrN9ndF6qaZCeTV/MQyQS7vX1B6Hb7L3mpeXpA95lkOMPXkwxOLnQmQXlJgc8eFmHDfcnxR34S4mwDdFGABz7fnyxDB6P0kkgh/UFcFZhwCgz3scAyiaJ0DsII3NHp5eho/61mSCvEinaKfTAhsXbv5eFkW+kb9eYtEJDz2oE/ZBbtVqW7OsV4hgbPj1W6RCiFvXh000/OtvsOp08+kY5msXrUyRzpClf5i/nJIyMMxygaK0mpaGU4oo76k4YSuPCm4IeB5OK6VCS8Fdcw5xP1YAa+PQDeqq5Y8fs5GNYs+9PtIHM3Bhp8ZIFuv840TiUc+utn1F0SxW3hV0kPCh6qZEl6EYydmm7jPX70Hx51AzKqYzVXKAOZpuKXxNHnRGhf0GhMbFTdxi/k4LCl4XCbfSN4+ooV6CP6DpkUpvvEyVC65y6rFpUZ8tt0D5JGDMe45bcGgTkv0tDsK5PLA+6++TmQyNIaLnQRcOeUTmLYb4CzuCxaMIqlBapGcg1tA5xUEJnL8YfBhnumZd7RZfs7Xx9/vUDITfGI8z6W8LW7N+AcMfyIHrGd0Sq7WRAps9lIjDEk20Ao2+a6Z55Kv7sBj1u9UkulAPbFSlXJ5SdCiyPdKI08yq/lJNv3HzqFmf8eyLkE66SirH5jxRriX9VZE8Ke6rFvketz3Gy9kiZ4TFjaFf4lGCQwrbxIFM9mz33FEq2M0g9XqispG+OSDTTKkfa2UlXof/DBIt8URN2hI5AaC8GhWe4DwsBDTLO9mDluWAgyF+bwCGYuPCDk+BKnTkdqnWuOIWqvQzShc8AkXXgRC4EyfLD9sPCR7nu0SXVVkAes8FIh6QI5gKbTcl4kyxmaVElLr3PCBuGhI+xe/rne77o4Bje8EJLLdVbnwXXq57pXG7ONjqoyiILp03FNlrGt+omK+Fbm7eJr/mONdCKRsp7d9faTpFitlRyqavghakHet4sD3x+qjwqmmmCEHLvlHbfiQAP1qX2Iao+dQXHSor2OVuwZsvR9xr3U66NWmZrvXszMG0kQgvIFHo/Zu8gSxyl/wwd7rxHhmyOvJ9gb5ib4tvPThSeDCzAqfH5pv+8K2Qeo0ZDxqrWzv/evyMJQrRzu3ujTYJfIlnPdUuWggLAOsVbkFNCcJapC3zbNGiEC3GAcyi/xMgwvnI6cUCvKBgAA9WU7vUDDhfOGIFPXGtMDwWrGSEVhcYbVdMsC1NzIqRBacV1t9KhPz5XbvvlHORtXe2Lm0CG8DsKpDejQMINfl0+fsOwO+qQ2ybrGLjyxNntPf4DERYBdId1vo+RY0R6F9r8kgmn/PJngm0c/aYlBSTw6iXb6TcPUcTIrYZGek/xEk9+cRkzbxzAcXJdyrPDUulKCNQv3E/5PzLdUeT0h4qVHJklFs6BQ4IvB3oT/7/9sKH8FAOqNZwyWsXwYemjdqe0N5mL2xxzXHCEsl4oqcdZvOfJ40Jv2YT439Ry0F2qKC8y5Pq13S64QxHXv3lG1iVEhC5lBBwlBMz2qYblRPP9sIPdbj1zYiM9jSvmlYymk9JDUrPgc2S2FAXPhX4ypqtDJ/Fh8YmuVvQ0G+M0KI+3Jrcn9SZi61EFeaY+ZeTT/CwirGuD4+MIRhyuIBXI+tMPdNfbaUxOu7v4iZtUTQjempfB+mm95TKZhhXKkq2HF+jD/JSYVqEVob5cECpnlLYjHw5laxYJniotHbNuMBGz+orXAAM0DqQMINInx895k5Ea7MqWdFg/hMWWdCq0iF347kfd64TuYLaOHjWusRO0ocTkx+B35FWUMB+hXliCFw4VYxwBJYe7KV4EBxWoY0EAu0ag41xBmfYzmJbF/tSF/i4pgxEqceZecIAgv+/ONgyvlWKAMMrdliFfjGHNSJHIIQo24tMJzd1qqeT7XAZuOCVG0xry+KS03DTZYiV0FeZeZ4NVErHQpEn5tZy19R8i4NYJeb9MfsOfT3lvT01zC98iD1NCDmOqg1yORncvOlxn/b0yJEIJpYBjixZN8eocFGiu08u4JAimdzkv3xKItMI+tvxYagjvsFqIt/gjwujlbiJQMo/X5Op7WYIEyY/6QFV4KYagcEFb4kJRGdHYNOZ+upuFqMannS67scTec5cZBUtn+u3EDKtnOMMElMm7lX3CqL6wYjj7ZbhgRI+5Vc1DiirCaKH4z7NjEe9ExgpkB84fr+3r/HgJD1J0vQjOVcp9VVQkGQZmaLsl+880IyaG+iAwIg0ZkGx6HOMOAES9eXFUXWiCIl1P4M9PJcMJjpAOgZG7dEFWRPfdU7Cl0BCh8on/RPAh1X1OyTj0Rq5H9UQ/tikIkAI1UeTtaIhWsS8QXQEqJa2O5PWPiKgvAMYO07yolyYudYGH3xStiWJGKmhQ1HtR1SNnA9smi+l0I3hjgECAKjGo/5OAe6HL5NeagmUR5V1o3WXgj7jvCf9yl7uQdPXr34olwx8w6RKakATSPHVRjS1CjvWGCQ2tyauFw1x1tJExzozgvk+lLGAPofC5w2D0a9ZFEXeRNKG9iHn/YMBOEloHmZmrHyIxKma3XX7pFl8nCL2wk3WR3vHr/RJxd8rSonNYn41qO0/tDfiSyvzkh6kXrX2yWOoGAt1LGXc7jzEcQjH6Vfr00pE6uZCyCkUJwbDPCQKi717angB1g4krwWyh3gi0x7ysU5LhvB+ErFohAAArUIekCYb12jyU/5DlPa2ATYa6v4EoYlLxctFii7s+SCCiHi+jG4wiFlglaLdRs/nEW82GIVTgRKEjnf5caGBIVqpUvMb7FfOciGkcP5ZeNoNlo5EsS9JvWZYv0AxzrsN+guLD3h5+AvMOhRr3mBfG9vZCPnxARi0/1JKp57TE250fsV+5/dEMngp+Oqm4JT+Rl4azhlZpCFV7a3n1A4BCtxxuWmnGgzP9NdaWUPcxUJHrEOceeSXIT5DEf33LM8Fv2bbdh0QeKRgFiJuvgEKRoC8UJUNI+7DVYJCESF2IgVWJ7NEywJGCGcXqQwHW0PWtsNTaH/gTgut5I7Qw8VIzF67K3P7jk7KIBs2NQ9vkbo96Sd9LQY4AqcRhORcuIvgG4gOXt+dBtWWFhtHI+E00uS91EzZdrna7hWgU4BInaKRmcOkSOYkKzTnkTstBWDYuu+vB6Zp75/8CoG6/uP/mqXwKLfiz/v6AtNXBodLcLELVIR1BqgMS0LT3vJx8eUtAPFhW3wViKzVi2DfitQndmekdGs6TAPinzlldzcaaod/q25ajB4HLCwmyaS+TRvk5uOAgpQ90K4tWhj19fsAuEaO0JYacSiuoAzBbdQv9GpaNwfLl/whbz3fmMRR0av/VpvganczbIsMAuYsdBVb/B6FUNUltfwRP4ZwT7pjt+7vfjESdz7gNmWRmjDsjK0gMdgyUGSk4glMCaPaRYaGWpb6jGl5XvOhx9iEi6he7oDWoAnHwiw0siVZK7C7pnBnJhNEzwVP+qVzAIKnzwOSEoK2yiOvgzlsawi4lhZwxoke4RBrWLW1a7QxT6uMV8jmMLt4F/qpkaksytgwUqieycBLJrlrjCK1bFGCfPmN417i3OT1Ca/YX00hobb8t4WWY3S0bum1ZIlNtETuGAD6XI1ZPDk1rOw+V2YsX8QKzoCHRwC+K/7Gy5YbJKUhssaSAcbBeDZKsDEYzExIKucmYuz8/cM8A2Tsq/2cEFfbdyPNPlcz33IdOPhBy+2rgV2t5CliorJC3l1oEwS+ci5AtvW9vIuYxzMT9+4LyIIWdgj9SoxXYkjLPAkKwJ5IJbwwlzi6lOcSb1HUhfvO28ZzdAAFcAxAbUyoaE5gpuYYzkl3RQdeUMuPxktCb+vql1cZIiGaBr0z8NIpEiT3Dy4OxiIrj4CYguGSooZeeCAGXlISreJY/vhZqPqITZ+TwVzprUMmDoyW/xBkhX403/DS7DLvQtv8yyqV0esdrR5WkeNSqvU3sJ0qHwnHK4HnNCNv9gakwt1Svu03UOg6Sj0kpkWt61+QJ1l4utRRXEMw3q0l0kA+DJk9/aCy3vaP+nwiOE4FE0dPkuPrqSezjgLQAYJe8DVqZZ8/FjjPxPl9vB32gfFyiEUvNDEkE1orHJ4E9R51huysHLtuYpglbp1qRqTx/ExobQtHB4F+Sg5/sQ8/u0OqZcJkHTUdfDyPCOuSi5oY4+lQqEov/yNDZRB/it27OD/pP99qvTmG1i3d2iW1rY+9mQOoyTj87hJWmNFhjIglt7TbkznklJbdUVzqXZeMrAkzaz8XxKBs1H4YLvgW80s8Im7RUZwrWubk/0j0Jec4gTO1FHTeQ7D/vFpKy2GNJPtDCY1kqKCeCXOu38dbA7HLBHLL7A/pKyALmswA8vkSJAzdSJmM8XtIlF8E8VehJdBi5sLqbzUEgjza+CLvfH6QrSGTAGRARnQkO+Dk4aMxDQNpWuYgDMD1wTrxG2yHSPNR6r2HGBAxrNZBOMcMQns38SCZK5CJFp6LpWg3ovIDPxQV45S3g8EVo6RqnPv/xs6YvtOqx/s323uhvtESERTwwzm0c3rjGklbG5wYzWoSben1YQ+g6oUTMek9CzLMpxyTJwCKFBV1OzfLuwm1AJja7UcBew/SLnfPHgm09lozzMshH9KgVA/oRkFIczEOET4cToTBtvFxP9cSh4LZzl6NGJ9YEdhUXP/IOL1iYGw/zEE4Q55xkdz/RplrFzuHwSj5bVPfmy+nnz8vJ7Wr9hhHEq5r8+ikYChlEfj7MXwglyPZGEMV9YjKtocmr9LYJHDzHjTk151N7atJsL9MWiVojQyG8pBqROMe0LhdfrrkYnWRTnWVGFQqwhezvfYBpStpHULGOOht7ANzmMk7oMJVSpVP/UtU7TDi7OSMef6xrKUjk4TgADySmSfS0ci7wY7VAUTMDrRkAzQ6fvQwh2b01FjuJhLepHBWytH5zFr/vkB9WLeSSbiYSQVPabzk3JvCnWmWGnZrWqZVT3fx4VOtJCPQ1Z/4lcBUL5++0IG48AskG/5/oIyBEqxjaB4Xx8Wu/2lJxyUA8LJg7LQelH4n7vyIbojGSkQjZS1VrQOTNgS1pAKm09tMfwSXSy1QCSsCt6OQ2G4BTwxcgaBUGwubpO9hpYkZ2SkmgZsPPimkbrwv8tmu0pvuQMZWhUakkQVMARQXBxE05UPrKMzgsL7CHF+ReY4SvedOfFoFDjmkoAA7BmHk0EdJ7NXFNF/djLtu7IA/yAX+0G31ezS8t35eoy9NDOc1rCJBYyt/yRcDpgOZjBvZjPLDDkJofZ1E8ByowvAcCu4GxIqesl+Al+QNQQ7z7ZmAggtpwjJdd15evCz727Tp18iH1vooO1RISpsb+wFOJfUeb02tFBT0aarG1m0scafv7OMNQOMt0YdZLGRPJ771JzpwVJk/U2BusVy1k62A9lCUw8cY2ANtvWMDgNd7EZw4v14Zijb5q1h2uTbx175IVK7HSWpDDkHZHnPN0tYzyy3HLDUfZMhMVnnnLcjjN3JERa4Mw35O7iPSetmicaiJTU9YANKqBLaXqUxEW2FVaL4f5fnygoTdf9Xj7gIdnanJqUWlZwMFWBFigNst5cSMXP+0ah2cs1K88INkeGijJwUlPNZXb+4ythKDwPRVPy7vTA5ejpvrafAmM4mLguCM81AAFL0/x6Z9gYEDXN8Vt6qrTBAJi8CSL7GcCGxcFrOaoNRsw/xA36s1j/3YlFwJIL+tjbDNh4C5LTyv4AAA='
AVATAR_B64 = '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'
MASCOT_URI = 'data:image/webp;base64,' + MASCOT_B64
AVATAR = Image.open(BytesIO(base64.b64decode(AVATAR_B64)))

st.set_page_config(
    page_title='Fateen | Lotus University Assistant',
    page_icon=AVATAR,
    layout='wide',
    initial_sidebar_state='expanded',
)

st.markdown('''
<style>
:root {
  color-scheme: dark;
  --f-bg: #091827;
  --f-side: #102332;
  --f-panel: #132a39;
  --f-line: #294353;
  --f-lime: #a7fa82;
  --f-ink: #f4f7fb;
  --f-muted: #a4b8c7;
  --f-gold: #eeb46e;
}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
  background: #091827;
  color: var(--f-ink);
}
[data-testid="stMain"] {
  background: radial-gradient(ellipse at 90% 0%, #172c39 0%, #0b1a29 35%, #091827 78%);
}
[data-testid="stHeader"] {background: rgba(9,24,39,.94);}
[data-testid="stToolbar"] {color: var(--f-muted);}
[data-testid="stSidebar"] {
  background: linear-gradient(165deg, #142a38 0%, #102332 58%, #0d1c2a 100%);
  border-right: 1px solid var(--f-line);
  min-width: 310px;
}
[data-testid="stSidebarContent"] {padding-top: .25rem;}
[data-testid="stSidebarUserContent"] {padding: 1.1rem 1.3rem 1.6rem;}
[data-testid="stMainBlockContainer"], .main .block-container {
  max-width: 1200px;
  padding-top: 4.6rem;
  padding-bottom: 3rem;
}
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li,
[data-testid="stWidgetLabel"] p, [data-testid="stRadio"] label,
[data-testid="stCheckbox"] label {color: var(--f-ink);}
[data-testid="stCaptionContainer"] p {color: var(--f-muted);}
[data-testid="stSidebar"] hr {border-color: var(--f-line); margin: .75rem 0;}
.fateen-brand {
  display:flex; align-items:center; justify-content:space-between;
  color: #b9e1e7; letter-spacing: .16em; font-size: .67rem;
  font-weight: 800; margin-bottom: .8rem;
}
.fateen-brand b {color: var(--f-ink);}
.fateen-card {
  overflow:hidden; border-radius: 16px;
  border: 1px solid #769759;
  background: #f5f5f3;
  box-shadow: 0 0 24px rgba(167,250,130,.11), 0 7px 18px rgba(0,0,0,.2);
}
.fateen-card img {display:block; width:100%; height:auto;}
.fateen-card-text {
  background: #f5f5f3; text-align:center; color:#123041;
  padding: .15rem .5rem .95rem;
}
.fateen-card-text strong {
  display:block; color:#264d39; font-size:1.55rem;
  letter-spacing:.14em; font-weight:900;
}
.fateen-card-text small {
  display:block; font-size:.56rem; font-weight:800; letter-spacing:.14em;
  color:#172f42; margin-top:.22rem;
}
.fateen-eyebrow {
  font-size:.72rem; color:var(--f-lime); font-weight:800;
  letter-spacing:.15em; margin-bottom:.85rem;
  display:flex; align-items:center; gap:.6rem;
}
.fateen-eyebrow::before {content:''; width:8px; height:8px; background:var(--f-lime); border-radius:50%;}
.fateen-title {font-size:clamp(2rem,3.6vw,3.1rem); font-weight:850; letter-spacing:-.045em; line-height:1.12; color:var(--f-ink); margin:0 0 .6rem;}
.fateen-subtitle {font-size:1rem; color:var(--f-muted); margin:0 0 1.6rem; line-height:1.55;}
.fateen-rule {height:1px; background:linear-gradient(90deg,#56794e,#294353 40%,transparent); margin:0 0 1.4rem;}
.sidebar-label {color:var(--f-lime); font-weight:800; letter-spacing:.12em; font-size:.68rem; margin:.25rem 0 .1rem;}
.sidebar-note {color:var(--f-muted); font-size:.76rem; line-height:1.55;}
.fateen-message {white-space:pre-wrap; overflow-wrap:anywhere; font-size:1rem; line-height:1.65; color:var(--f-ink); padding:.1rem 0; text-align:start;}
[data-testid="stChatMessage"] {
  background: rgba(19,42,57,.55); border:1px solid #263e4c;
  border-radius:14px; padding:1rem 1.1rem; margin-bottom:.4rem;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
  background: #172f3d; border-color:#34515a;
}
[data-testid="stChatMessageAvatarAssistant"] {border:1px solid var(--f-lime);}
[data-testid="stChatMessageAvatarUser"] {background: #284938; color:var(--f-lime);}
[data-testid="stBottom"], [data-testid="stBottomBlockContainer"] {background: #091827;}
[data-testid="stChatInput"] {background:transparent;}
[data-testid="stChatInput"] textarea {color:var(--f-ink); caret-color:var(--f-lime);}
[data-testid="stChatInput"] textarea::placeholder {color:#96aebc;}
[data-testid="stChatInput"] [data-baseweb="textarea"], [data-testid="stChatInput"] [data-baseweb="base-input"] {
  background:#142a39; border-color:#3c5864; border-radius:12px;
}
[data-testid="stChatInput"] button {background:var(--f-lime); color:#102332; border-radius:8px;}
[data-testid="stChatInput"] button:disabled {opacity:.5;}
.stButton > button {
  background:#173443; color:#e8f1f5; border:1px solid #355663;
  border-radius:8px; text-align:left; box-shadow:none; font-weight:600;
  transition:background .18s, border-color .18s;
}
.stButton > button:hover, .stButton > button:focus-visible {
  background:#244737; color:var(--f-lime); border-color:var(--f-lime);
}
.stButton > button[kind="primary"], .stButton > button[data-testid="stBaseButton-primary"] {
  background:var(--f-lime); color:#102332; border-color:var(--f-lime); font-weight:800;
  box-shadow:0 3px 0 #568848;
}
.stButton > button[kind="primary"] p, .stButton > button[data-testid="stBaseButton-primary"] p {color:#102332;}
[data-testid="stMetric"] {border:1px solid var(--f-line); border-radius:12px; padding:1.1rem; background:var(--f-panel);}
[data-testid="stMetricValue"] {color:var(--f-lime);}
[data-testid="stMetricLabel"] {color:var(--f-muted);}
.update-card {background:var(--f-panel); border:1px solid var(--f-line); border-left:3px solid var(--f-gold); border-radius:10px; padding:1rem 1.1rem; margin:.65rem 0;}
.update-card b {color:var(--f-ink); font-size:.95rem;}
.update-card small {display:block; margin-top:.35rem; color:var(--f-muted);}
@media(max-width: 700px) {
  [data-testid="stMainBlockContainer"], .main .block-container {padding-top:3.8rem; padding-left:1rem; padding-right:1rem;}
  [data-testid="stSidebar"] {min-width:0;}
  .fateen-title {font-size:2rem;}
  [data-testid="stChatMessage"] {padding:.75rem;}
}
</style>
''', unsafe_allow_html=True)

WELCOME = "Hello! I'm Fateen, your university assistant. How can I help you with Lotus University today? You can ask me in English or Arabic."
EXAMPLES = [
    ('Course prerequisites', 'What are the prerequisites for DAI313?'),
    ('Campus locations', 'Where is the library?'),
    ('Staff contacts', 'What is the email address of Omar Makram?'),
    ('University procedures', 'Which four academic specializations are offered by FCIT?'),
]


def connect_db():
    if not DB_PATH.is_file():
        raise FileNotFoundError('isaa.db is missing from the app directory.')
    return sqlite3.connect(DB_PATH.resolve().as_uri() + '?mode=ro', uri=True)


@st.cache_data(show_spinner=False)
def database_overview(db_mtime_ns):
    """Read database metadata; mtime invalidates cached counts on replacement."""
    with closing(connect_db()) as conn:
        columns = {row[1] for row in conn.execute('PRAGMA table_info(faqs)')}
        if 'intent_faq_id' not in columns:
            raise RuntimeError('Incompatible database: missing intent_faq_id. Rebuild isaa.db with the latest build_database notebook.')
        faq_count = conn.execute('SELECT COUNT(*) FROM faqs').fetchone()[0]
        variant_count = conn.execute('SELECT COUNT(*) FROM question_variants').fetchone()[0]
        categories = conn.execute('SELECT COUNT(DISTINCT category) FROM faqs').fetchone()[0]
        sources = conn.execute('''SELECT source_ref, MAX(last_verified) AS verified
            FROM faqs WHERE source_ref IS NOT NULL AND TRIM(source_ref) != ''
            AND last_verified IS NOT NULL AND TRIM(last_verified) != ''
            GROUP BY source_ref ORDER BY verified DESC, source_ref LIMIT 5''').fetchall()
    return faq_count, variant_count, categories, sources


def new_chat():
    st.session_state.messages = [{'role': 'assistant', 'content': WELCOME}]
    st.session_state.pending_question = None
    st.session_state.mode = 'Chat with Fateen'


def ask_example(question):
    st.session_state.pending_question = question
    st.session_state.mode = 'Chat with Fateen'


def header(eyebrow, title, subtitle):
    st.markdown(f'''<div class="fateen-eyebrow">{html.escape(eyebrow)}</div>
    <div class="fateen-title" role="heading" aria-level="1">{html.escape(title)}</div>
    <div class="fateen-subtitle">{html.escape(subtitle)}</div><div class="fateen-rule"></div>''', unsafe_allow_html=True)


def render_message(role, content):
    with st.chat_message(role, avatar=AVATAR if role == 'assistant' else None):
        st.markdown(f'<div class="fateen-message" dir="auto">{html.escape(str(content))}</div>', unsafe_allow_html=True)


if 'messages' not in st.session_state:
    st.session_state.messages = [{'role': 'assistant', 'content': WELCOME}]
if 'mode' not in st.session_state:
    st.session_state.mode = 'Chat with Fateen'
if 'pending_question' not in st.session_state:
    st.session_state.pending_question = None

with st.sidebar:
    st.markdown(f'''<div class="fateen-brand"><b>FATEEN</b><span>/ LOTUS UNIVERSITY</span></div>
    <div class="fateen-card"><img src="{MASCOT_URI}" alt="Fateen, Lotus University assistant">
    <div class="fateen-card-text"><strong>FATEEN</strong><small>LOTUS UNIVERSITY ASSISTANT</small></div></div>''', unsafe_allow_html=True)
    st.divider()
    st.markdown('<div class="sidebar-label">SELECT MODE</div>', unsafe_allow_html=True)
    st.radio('Select Mode', ['Latest Updates', 'Chat with Fateen'], key='mode', label_visibility='collapsed')
    st.divider()
    show_help = st.checkbox('Show Basic Interactions', value=True)
    if show_help:
        st.markdown('**Basic Interactions**')
        st.markdown('<div class="sidebar-note">Ask about courses, campus rooms, contacts and university procedures. Choose an example to start a conversation.</div>', unsafe_allow_html=True)
        for label, question in EXAMPLES:
            st.button(label, key='example_' + label, on_click=ask_example, args=(question,), use_container_width=True)
    st.divider()
    st.button('New conversation', on_click=new_chat, use_container_width=True, type='primary')
    st.caption('FCIT student assistant | English + Arabic')

try:
    overview = database_overview(DB_PATH.stat().st_mtime_ns)
except (OSError, sqlite3.Error, RuntimeError):
    LOGGER.exception('Fateen database is not ready')
    header('FATEEN / FCIT', 'Fateen – Your University Assistant', 'Lotus University in Minya')
    st.error('The knowledge base is not ready. Place the latest isaa.db generated by build_database next to app.py and chatbot_engine.py, then restart the app.')
    st.stop()

if st.session_state.mode == 'Latest Updates':
    header('02 / KNOWLEDGE BASE', 'Latest Updates', 'Reference information available in Fateen.')
    st.info('This view shows the locally stored knowledge base. No live university announcements feed is connected.')
    faq_count, variant_count, categories, sources = overview
    a, b, c = st.columns(3)
    a.metric('FAQ records', f'{faq_count:,}')
    b.metric('Question variants', f'{variant_count:,}')
    c.metric('Topic categories', categories)
    st.markdown('### Latest recorded source verification')
    if sources:
        for source, verified in sources:
            st.markdown(f'<div class="update-card"><b>{html.escape(str(source))}</b><small>Recorded verification date: {html.escape(str(verified))}</small></div>', unsafe_allow_html=True)
    else:
        st.caption('No source verification dates are stored.')
else:
    header('01 / STUDENT ASSISTANT', 'Fateen – Your University Assistant', 'Your guide to Lotus University. Ask a question in English or Arabic.')
    for message in st.session_state.messages:
        render_message(message['role'], message['content'])

    typed_question = st.chat_input('Ask Fateen anything about Lotus University...')
    question = typed_question or st.session_state.pop('pending_question', None)
    # Always clear an old pending shortcut after a submitted question.
    st.session_state.pending_question = None

    if question and question.strip():
        question = question.strip()
        st.session_state.messages.append({'role': 'user', 'content': question})
        render_message('user', question)
        with st.chat_message('assistant', avatar=AVATAR):
            with st.spinner('Fateen is searching the university knowledge base...'):
                try:
                    answer = get_answer(question)
                except Exception:
                    LOGGER.exception('Fateen retrieval failed')
                    answer = 'Sorry, I could not retrieve an answer right now. Please try again later.'
            st.markdown(f'<div class="fateen-message" dir="auto">{html.escape(str(answer))}</div>', unsafe_allow_html=True)
        st.session_state.messages.append({'role': 'assistant', 'content': str(answer)})
