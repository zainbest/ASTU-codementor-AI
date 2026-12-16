import inspect
import base64
import streamlit as st

from api_client import ask_learning, generate_exam_api, grade_exam_api, agent_chat

# Uploaded language and DSA logos (embedded for reliable local rendering)
LOGO_PYTHON = "data:image/webp;base64,UklGRjwZAABXRUJQVlA4WAoAAAAwAAAA/wEA/wEASUNDUMgBAAAAAAHIAAAAAAQwAABtbnRyUkdCIFhZWiAH4AABAAEAAAAAAABhY3NwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAA9tYAAQAAAADTLQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAlkZXNjAAAA8AAAACRyWFlaAAABFAAAABRnWFlaAAABKAAAABRiWFlaAAABPAAAABR3dHB0AAABUAAAABRyVFJDAAABZAAAAChnVFJDAAABZAAAAChiVFJDAAABZAAAAChjcHJ0AAABjAAAADxtbHVjAAAAAAAAAAEAAAAMZW5VUwAAAAgAAAAcAHMAUgBHAEJYWVogAAAAAAAAb6IAADj1AAADkFhZWiAAAAAAAABimQAAt4UAABjaWFlaIAAAAAAAACSgAAAPhAAAts9YWVogAAAAAAAA9tYAAQAAAADTLXBhcmEAAAAAAAQAAAACZmYAAPKnAAANWQAAE9AAAApbAAAAAAAAAABtbHVjAAAAAAAAAAEAAAAMZW5VUwAAACAAAAAcAEcAbwBvAGcAbABlACAASQBuAGMALgAgADIAMAAxADZBTFBI0gYAAA2whmzb80TaZZsWsmYtnyTb7CKuGUJgnGJAlK9lq+zXbDDbpxfItjBh38HFwvTm+GfYZvnjkC2yTTIIZpEpIhsnSG8LOkUZy1RbfqipbyTX156ImADIb7RGnRAfF6tSKZWKjRvWR0VGhCF061pcmH/y+NGD2dmpqcmJu7fHx6axhk1OT0tNSnweIeWwiMio9Rs2KpRKlSo2Lj5BrcHo8FB/X+/gGmOTXqfNzkJoPPr5xKTUtPQEZ5ejs+PhmiA5d1tOBkLviqxsrU7fc7XdPhjU4v5YkBeGUL4uZ1uuq9XWMhGcXnzZmAkGpuQV/LH7h+abwSbrb4URIKLB+PKitckZPKJLi1Sg4+bCv0011k0Hhdw3C0HKHUXF1s/tsle8KwzEDN/5pqu2Qdb2HAA9Dbv0Z2tka68JFM04YDx+QZZKzaBpoim/ok52DBKommnWSG2y8lSFFmzNlxzmGfkosYCxe/eX18vE02fCwVn1saWD9+Tg1XLwtsxk+S7wyrVg7nPnHZYAi/0c7D2y5c3JQMo5Bf6+8snhq4HzxiEwOP3S6cuBsrsAHI5qtF0MjI9eAI1rRqoD4dONIHLVo6P+92kYqCy5jvrbRxtBZulRtX/tfgF0rhq56E9vFIDQNbbL/pNzCJRuPH3VX2JPgdNRlw5P+snnYHX6J2/6Rzl4/coWiz+8qiUWjji+893T5aD2ecs9n50Bt58zHfRVSTi5ULZU75unLKD3sfIZn1SA3+r9Zl8YtATDXkebDyRQXJK8VwqO52vqvGYmGcwV3toLlmfmX/CSiWYwHffOHvA80VjjlQNEw4Gz3igG0zP0DV7YRTXsqvUsN4xrBpfdozdB9jc/9yS6kG07rdMelILt4cV1HhTRDUWN7mWp+LZjyunW30D4vzW5Vci4Qqs7L0YwbvPiTTdeBuVfbnbDyDnjD6vFZXLO0D2xyh9B+j+2rFLAugLbKnmsy2tdKTmMdSmuwRVyQftc+wrbeLetfYUc3uVcXbYpg3e6nocA9CC+vgOAjnm6TgBa5mkdALKZl90FIIt5WU4gGcxXJAwinXpI70Ua99L6kMq91H4kcS9pCIncSxzG89x7fjQa3I+GhnzQqNmnTmBfQjz74uPYFxfLvlgV+1T8U7JPyT8F+xQb2bdxA/s2rGff+ij2RUWyLzKCfRFh7AuD8L/wv/C/8L/wv/C/8L/wv/C/8L/wv/C/8L/wv/C/8L/wv/C/8L/wv/C/8L/wv/C/8L/wv/C/8L/wv/C/8L/wv/C/8L/wv/C/8L/wv/D/v0u6wsjnWowg3+JCJPkW5qPIN/9kPfmePN5AvsePNpLv0QMF+R7MKsk3y78pFfmm+DcZS77JiTjyTdyNJ9/d2wnkuz2uJt/4mIZ8Y9OIpt40MPo89UaB4UTqDQNDSdQbAvpTqdcP9KVRrw/oTadeLzCYoCDeg9sAnFnEcwJAVzbxupY5tMRzLOvUEa9zWYeeeB3LHvboaNeJFa/m0O7qSu3baNe+kj2XdvaVBl0ppBvAqq15pGtdzVZAOttqLX8kXctqE90GyrXBzR+MlPvBneaXKdfszs3FzYT7DW5bCwlnda/pb4Rrcs85tYNuv8LDxiK6NXpSVxxOtqUGT6atO8n2BTz+/E2yfe6Z3WWgWhu8WLuLarXeaNBnEK2nwxs4e4BoZ+HVGmMizYZ/8A6Om2h2HF6+kJ9Jsu4r3kKFmWQV8HqdJp9iV8a8B0mimAQftjn2EuwCfGrer6bX+DnfzJQfo9cH8HH9Uhm5vobPD5qeo9bvx313z3KeWvvgh985jhDrM/ilZcsrtPr+mn/gzU/SSdVbCT+dPHwpilLzb8Nvr55upFQR/PiyrYZQe+DXF0eq6PQx/Lz6kUQmCX5/1CVRSUIAHn1URaSPEZDVIzU02oMAvWhrjKLQfBEC9vLpS+kE6n0bAXz18Cev0Of7SgT05JtbjpDns2sIdIvj/HPE+X0fZPA7i6mMNl8fhyzeO7h0TE2Z8Q8gm/Xl+/cS5sI5yOiM2SHlk+WKBJltkzTmTKJ0V4xBfusq8k2JJBk+fgXyfOG48UAGQXrO/gD5rjmr32UgR1ttB+S9odb15s5wWix98TmCoP1za3HRDkr82tiAIDld1zj1t8LNZPjN2oSg6myyLr5sNNCg7YdmBOGbzT90/7EgLyXkN9Bqa0HQnmixtbpyt+XoQnadV9vtCPqD9varPXqdNjtLEVJ74OxydHZgzfiwo9PR5fxDRlpqUuLz0SGu6dHhof6+3ttYiw719PUPDY9Co06Ij4tVqZRKxcYN66MiI8JCOK7Fhfknjx89mJ2dmpqcuHt7fAzyC1ZQOCB0EAAAkI8AnQEqAAIAAj5tNpdIpC8xqCQUSMowDYlnbuFxHkzM0nAKTrwB+gHiAfQAniJz/1vfJaM71/XP2+/rH7h9Vpu74y/k/QtHj7Jf6v3JfNz/O/qr7jPzv/zv658AX6qdJ3zAfsZ+33vO/7z1Xf4r1AP77/evSq9lz0G/3K9Ob90fhu/sv/Q/cz2rv//2evSjbuZbu1GYmDL5L6vAeS8AL4kVUF27m2oCgA2XjbUBQAaC7dvuJsvG2oCgA2XjbUBQAaAiP/4n4nTIbagKADZeNtQFABsvG0CRtkAiCdx1pVGbagKADZeNtP9IKgKADZbV3DGkyZ0FjpdIYWPoGjDHWlUZtqAoANl4AjpFjw2NJ79OTMFug2BBVS7WtH7ssbu16dVGbagKADZeMpdWRtIKidF3CAgTTRBeLk0AgGYLfbZ6uNg5T4kmSGXjbUBPXDyBJ/l4DXq9aiTIt0GTSQghbxFzJJduei0qfd7NnCgA2XjbUBQALsNdiGYXWJJZyQXWAA2LPa0qjNtQFABsypudiO2wgBOFXLyAJb/8giflyYMB0JtqAoANl4yJsvMr/Smop4tVhD5WVJR9ol4d2L1gwZWEOIMAA6MEKtgCRKwK1p0GuV5y0JCQZeNtOeXT7wFKNbl7EljsyADZeNszQTYRVwqo9OxEGtfBk20/1tfGcLfv81FkjfKxQmIy8bagKAA+stITjxh8Nzvf2Ym2oARNH3r4GgHQybbknqPxtqAoANloTvA9njJ4V/zZnRXuuOtP93JgtZtQFABsu9MRuMA5g0/Mjqe4L9eAtm4dx0zrZstytm9xsPp/fLeDySvKfXlM+/BGmMsUQuxwGdCtT7cDAbaf57bwfXibtCPTEKqJYyEqiDzVHFbLmMEXMWYBBZQtf6woAFbOL/rcqNC832VZCA6UaaTLg34CzDVDLTTVWSCFDLxvF8YkCgmG0zSQUiPyU9OLgA2XjZqDfIveDhD4uAB8ptTTKjmXwGeZCIw5xMryqM21AT/BWUfXwFwAbH+/gSaJxXed/sEXejBwVxTmFPltsGrTZeNtQE8Uzg/tHbSPIzbT/+6nhuKrP8MSYU6RHxcswfaMgUdhKIXGRWOHbwc02KnhUTzKgYDUb7MSzd1sUqjM3KICxYDyfyBpgkmRqHZZwQRK99xcTSP3T+pceoZaTu+uM89v7RnR6MIKjdptQFABscdKoARAsY9QE8eNjqG0+oTENOZyYyozbUBQAbL15IWVrY1b8rTZd76QTYb6VHqkPHCifbvw1Vav421AUAGy8bcKhdveHcyDli8EfhnELeeoIAfWXdyuUM7iI5uINJ4AoANl421AT6s5ZfQDI1RuXiyl9i376N4xlfAxCwpA28tK2Y6EvPRjHQil421AUAGy8bZ1j1jQND5E274jD88/izuyFRRkXZPfvaNn6oJbPZgEkyQy8badKqdJrz7MKhVUyoCgA2XjaGPxcAGy8bagKADZeNtQEZIpd9z/aSAoANl421AUAGy8bacb93FCTuddeuKTZeNtQFABsvG2oCMkZcAA/vnp6V/3rnmN5AEV6fM4U0yNn+C2L2X//TJn//pdQAAIyTPM2AAAMfDogAAEEUVs0X1bzDzRMznKEkaMlCCzrFKqQSloPIDJyEqNyfRydLEspIXgqrP+ZWRq3T1zmZRpjXKyeFph5Cf2BVbTKJ1OU/9Tm5h3OEQdP4Sj8UdCuRhjdBgD2Hp0hcT3LTuh+5ZLriLowgRxtpj3ka/Ux1uuTFm/dxrbAhwqjgjT+QAbkRmL9MMmRvOdelcZH6+efp2a3VTT4fOyHUR8deh2iloMd+XCQK5A1hYsry3NpXnuQ4nC4eIWnriVkE8axwS4eCugmdGtI7hKHMQPaDV4mGc6XKydv6My/J1FMo3QxLfFbUesH//k9oezetxPCYnC4saFuqLC1rBRggAir33TBJ3B2Su+9QTN2f3wcCaHIeYT3E2wL9Rbx8EBV4qpwDUfIaSuWgSOWoPzI5jfBnwif3N2NNM9KVhf0fKV4OmqmCljz3B8rD2AMasbSVzvcxz+1bdKweJfxzD7GoKfyk77NL7NAPHlCO0BFnoNsnoP9ijUZhHb3Emg7UzvAKGeORL5fLUPb/IdTz43hHOHrKZHE6ljXRWx3tYu6UsLhFR4bYDUjUHP9NzW2W1cdM2FHObJKb8H7G2nlsLq83R+mtGTjbGInnE40coyevJZKCJssz5ecFEst9iiAGPLUYWW0m/9+mPqDvySndkXnIIWKS1+6cyxnkD73URJBrGD2KcQSg+pIhqMPvVNAPKBg9j7R6D4wynlPvZ5mt1FN6Ryj9efybclAnxXz7f4c/BKv1kQmgBhrMaejUe+rNxwJW/GVDBTEGVjpRGJa1Rv6GL+orq6twAxOxXV/Kh54R6SL0mC4Dl8qijwo7r9741ZVH64eSmH282j7QWmL6wk3pLH0ljW6k3+yaC/doXYncTzE5hOBG3K6wfkA8DhfTB8T1Q6uCki8QqBJsElQWABUlcLShAAyKESQ1u5eM5sfRIepmyUGNQbR2BFLRenPS0BhZFoHshtaCpTq745WDTh85fdtl/udckYJenyuULy1rFEm1YCtuP0MNdu2uyJ/CWEU3vd9pxYU7Z/8G3T+cdmTIX3s+FtnAz1pMW0BRE3pH2qcvCZDyjiHE506zgFulTp2PBSul41yn6vBMTcCi1fUPNmUH8vwaDMd1lv21UKLg/CeBc87fp41W8Ih+W4CqvLGjcmDMlhjF1W++1a1wUmCihYFhNI++ZzE+pvyJRMyw4ZaNV5fnFzcvZDhfhw6KP3Cy7pQSCu3M6S1FIeeurGX4f7S5MpsvoQkcg/aaBoPv7dcBVUor4U2vf5qeAeU+eh0sCZ5+8r1RxBZ2U+DrUANMPB7F8GwTyGfWc7accKAAAXju/CZNHkPMnzbyRcnuaQaTElpf+DUwBp0EQWW9hJeKRvauVollqBjxbv3lMe9CgymQfFwZqSYReDoLh41rVMimK+mxso4ev1TIcxscTMZ1u2x/vYcxNIUA1xnHvgvyTRYEFSWG9AHlvzb3B+iOfA8jPsZk8e/eqOpuxKqcnt0fhKztaYtHiYj4tMGcL9BLryH6iUEU9LK2uOq9eMWyxvIdG3NfmFYHXKZAA+GevRSa/CJrZwFEcqYq5PHj3uNmWS5pxYwP8Vg8dEvdcpF8jI319arwg8kfAdFUoTbYZGgytSdIPLbBduyOgVHhs0cTvkV1M6ETx6WMUjSLtmzogICIdasvdEJbgNQDB8IH4ZDTPulJCNIqzPGVxAhbcgK6nQAhwETaEsvfjZTzz0zLU6DO5PcpFBp4f8YSBfzlBvKut5kJR1Ro+6zzfdidk22vUuO6h0XSaCANekSzGl3DHUJ5TJUoO+OWQ7mHs6/9e5QyVdgRh2cQ/ODbxcLIWQiJOVnZ1M6ywGWWuXHgLK3sF3Bga8pTgM4wDbGJESWf5Lwo5d/qxzryZuexinJl7yErPk2oDbJY1MDgRYXxApN1U+7zE2LI8QR42FHS+8KLL8EiDeHyY/bixgHZt95JB/b5IAuWxILFlw0Xj+unNv6oc5Uj9lP2Lv00kwCZT3/K2o8f1nI1JTCV76OvR5fyDljyE3nF5Q2TgJpDCRK2XppchWlBzCPEJMzqiaMDLpoRd6NbJ0Lf9QNjADeIEDJRYlsgT7xXjheLRv6vE4TYn5hrb2UqsjKUUH4bWgBDOdsuWeOZpSfp67E81hyaY0GP81zmxM2Yf1TK7Ay86ceYhPRjtd6RjrgA/g/UeuXaR+/2ly24VLIYzghWv3OEZKXvd5SuNdOheSsJjrJ88Jfrxv0Jq77CX+DWHncHxDeKbpLAF4SMoEpdLg8R+29dScKQtczI9Td2T2zx5/chUw8F0ykC6Q5/jYkk3rxYMtDxyv8QUjIJJ0kmLgrRZNr+T9Lmg8AmK5kq3uz9xTLsAVbhcaOS4IiGoaAFMECrb98lSPSs8mIMzMFXlmSrjRyTVVqAW6UQwhPG7K6dTMZT4zlReADXOPgpMefNfnn8W7QwbZ5xIfYxceIy48yxXTt+kG8sEyrQHIAAdC+nTaOz6yWs1AQJcCqjegmK5kYFPAAAFounH80JkMGxbv48aK9LYS7NsCDPSFK0758w63dSC/tZc/dtJLnrLas4Ba46A+hkZ/aoyKg+svSbymAOtsabKWmUw0aluCrv6nl8CC2Lrbmy276OlBJFU8UBm76+dX7cU+uKNjkIM9wtw5IMOUhWJ1XZkDzdhC9MApgGYYVI603lor4TuPuNTzOPyASMGnlUbT60y+nz0ETA3I+iE4li4TZzmxQC/hIpgyNf23ljoRsWQAbTbzBf9iEnvDsGmQIad/+UUj7s24MnZzSSCnE5AGt6YI5hOHoye9gAe8shCZEw6IBdfkj7wRxOHw8TeuupbSnCIW00WT9Oaqmsh692q7ic94JCIwcevz1cp+yi+jSQrGIp6P0matIvgr6XvRtwoCp+V0as9oJ6MZzfDKevQwTvJLuS9gyQ4MUDGADqTe4w+X6McHkyga34znplxyz5NMEPXYTqcEuFjDzqz1HJe27KMiPihLpHwieVwMoibwyl9jo7QM/fdh1Ug3WE+hHMeYJYoFMn1QxV3UmDn5L5/jhjaBz+Avfw1AKqyJtCxZI++/tJ5vTicTM4J/RqmzNMqLrEgGEZu8ap5p/qmPRXdTLVWO8jEJs0aLh+Rn/qd6glVELUZU8SIbdltoPh8kosd4CMQEHdL419M3ItVNSEPU7f77FUAU6u0IATirDEJakXmREODWULGwApegc/D5/KdI99SbdQABdfGFykT4n9i/xyhgIMQkrXJbVsrZN1YTgAAAPZFwGvynD3wS3R+CgrHk45Awdorgg55kPgs2tZahKLiQg5egMh+UdpDyNdxUgxMIawmaQ2Uykl6QI2PI4O9ojAh28K0MK1jF5ZSgXL5TTzGk6yRzNx4gITckEfoOZ77WdWWoi/aQZ32B54Vb35MUEqdEnxm5BFAhxDlhO2LJ3UjWv3ot+GHDHblnROHig98RqexIxIbk4QWcRKB7p2x/2JDTx6Gvzh7SvQjjTwWA6vi4JCZOGj31SdEn+18FC90r3melOpNhBp2qok9mu5O82KyHsYoQE70MEGPrVBCpZv0Y7gR6EavKyIQA4EflQzS3wJFGfgGfZYQ+Ol3mQZI1XZcfjVd0n9qT6NuFAVP0i0D4adUVckJ4BHIgdQGUzvw/zPxTgAENqnw0BHOpkkAK944E73QqSsq6dwb9MpqMCiapWQ1G0WjeKIDiKhkhaf6uFlux2MZeg/A28fuIMBYawTKorA43gysBcT0BdHYHs9WayAvhxZSm371uyXy+D722sjG2S0Xt+0P2Y+PZ8crdg3vC3hWLyhDd4gdoOzwbmw2EdjsU3Z93ieCSJpgTUG8zYS5/D6je8tZHk9G3XdiK3VXa81qXS/IBUzt5YQ2NW4phQGJK42Jr/kwtKJMbmJoJe0SiOihPYH4iAAAwMZWeoDxOWUOqUCbPmAwihhxzPC0zIQABSX+d0ESiTAcjPBoJCdosh7AZbp960AAADB+rV+ZKa0YgAAkP//nUE2YRgAMj6sc/Ulz2wkAA"
LOGO_CPP = "data:image/webp;base64,UklGRlYUAABXRUJQVlA4WAoAAAAgAAAA/wAA/wAASUNDUMgBAAAAAAHIAAAAAAQwAABtbnRyUkdCIFhZWiAH4AABAAEAAAAAAABhY3NwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAA9tYAAQAAAADTLQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAlkZXNjAAAA8AAAACRyWFlaAAABFAAAABRnWFlaAAABKAAAABRiWFlaAAABPAAAABR3dHB0AAABUAAAABRyVFJDAAABZAAAAChnVFJDAAABZAAAAChiVFJDAAABZAAAAChjcHJ0AAABjAAAADxtbHVjAAAAAAAAAAEAAAAMZW5VUwAAAAgAAAAcAHMAUgBHAEJYWVogAAAAAAAAb6IAADj1AAADkFhZWiAAAAAAAABimQAAt4UAABjaWFlaIAAAAAAAACSgAAAPhAAAts9YWVogAAAAAAAA9tYAAQAAAADTLXBhcmEAAAAAAAQAAAACZmYAAPKnAAANWQAAE9AAAApbAAAAAAAAAABtbHVjAAAAAAAAAAEAAAAMZW5VUwAAACAAAAAcAEcAbwBvAGcAbABlACAASQBuAGMALgAgADIAMAAxADZWUDggaBIAALBQAJ0BKgABAAE+bTSWRyQjIiEo0+qggA2JTd+H68BVnbX8+ZXt1/8j+Yf1v+F5c7nn7X9rHz+46vvfTHnc9C/8T/wfsD/pP0/fNd/tOrbjm3q4/wnJJvoXk08pvyPTy+3/a35nMKf3/gj9kH3Hs77C+AR+N/yX+9+yg+ZcF+532P1KJo/4AxAx3+sn/j+VT6r9hj9c+t56Q37qmoJZc9/lWzzVB0ZHZ0/C1I+U8YPJxblq3VrgtyEddx2uWQRdTHC8Z63WKIKq44CuJieuqPCHn33o+5Uoll76ADJB1/1qUmvS63d2QBdKDYcLzv6r1jVM07rewZsqjUl1wjyC3ZH0ju5Fed2+gXXIfhgf+sFMmxbyF6H4z9Kalyfallokq4iJdGVp99HU1V9H0nOdv4hVxYuIbtr9PWxIlI/7WNMw+BwfXzp2lTh2TpknxzYL+2ARuN6l7vfZBubkG1u6c7ro+q+kDIU5sk32xEsJMCVwlJJj3uE1s0/1xaQpkB4jLXfdeTBg/bjiLbZFpr4+TI8zcqLjMW4+3s89OdzDXiW/EXQWWInic+2J7PQEq6uL2wdd2iKR9V8qFq1xRbHKN4bhT/FeEJ2abTlBE6OKEx3Gvnv+i35G8mBAsZ2yM09N77zbwXk6j33jv8o7mBkPD7PJjhLFJ3utYgz+fbNW/uTFvD1rmiDHV1wIaBL8VJAE4vXBGMN104nGzDsA51KIjOR/MSYF2hpfjPFHh/9UvpF8LtkmfvVw/ubIKSXH1XJk3L695A8CuBXktv8Uauzlc7ZftdwAUi1aXAg4jhYetw2PDI92tR1l8E1zdRHmRA/zHPTxCjX1cuXl/zNQBEWb4JZYBBy3xfTrDfvNnN4/AAD+1/AA7Kj94k/Zw//qg4uh/kRhkyi84x1DonlXzLrTAsxOUfjZ9BTN/VG8EoNvmyKFodejlzOdGcmeaIE1Ntxetkwt9Lv8CwLAGLN8iO2+quZ0RvgWpdQ3+qzx4BVOn1zeu0wU5yLJZjf/PxxrjrqVLf7HgsOYqm9rmKqNTjMzI5lbJswl7bOVKB7XhupFjNmPSpBa2Ydkx0FiGUWBVCw36eQAAG+ed55mGANgRWWeeEnlNmJ2RlLPKufsr0da2HAkQUVOGIDHrJjMuyD9A1n3BgKWuP3th41xqGmcA+DBOHLq9naE97q7tjTrs3nlxYyi0Bc26R7lUg+iizyJquWutr9QvpJKHmGB98CFsc8sUMIivFYnJfd5opqbZiNJ5MBP9ItubUMit/a2qrX+IADDL02LI5JcdCoktrN+DK5LJVYAEvM8szhYlvWwj0NDNZbfTlRaG7sOBerSpmy7ABl0hyNIqnmN4R8hd9PPXS1or0mL8yEr4/Uk5lWAY2RxiCIGJgCmEcr6nzWZ22JaS7ZAkV18YAAJzgFa7Gzkq9Bhn5Vr3ruQF/Sk+WyKHP+aDlTB7/v3IoiEd4jwRTK2kINIKjP/xJcBmM7kaRuSEO8ITpvjh5VB7NhpDzXNCUCG5TF55FfmZjqChg4KpGZnjj7/PY8afrSJwMN3OGXwcYxTzi3bbY3/HKf3B/GSRczyGVPmTj67Fws2R/slP2ev474Z0SrsqiALb6p/ODQS40bpW9DyrYJ9D2MyG2zSxx3N0Q6LQkAjfGS9MVVJBRnACjalYH6NPaWdzSzYTsn6dVXuR/xUsl7+czTAlWZ+mQ/ULCERHIIShdNPu05SvIl//xZzbBA5SGWzuutHpdFEgy4o8dk//qFMfxmxB/6OPyFIxCOqSSHGDOtlaBu2QdVMcK2FjlMU/FPWjEL1Q6eFzktGKjhJUN+N5BVYkRJrua8h/ZrS59vGMcWA/nqiMT/TiUqvKcIi3OCXkWCNFynv3nhwxT9Y+sOOd5tNcLwCHLN8KXeyAVMTm+8VwOcFHKQeLTtmFkC/A3sfcMw8EU5dVDwI9gbzSFkkqGasZJM/C0gDrjOuww9NbbA59V8bLXzmoBNG10np0wUblr+AR1uJyv4oTTy8x0X6wiWNlQKbPaJHHIlTKyEijuRsbJSLNwlMxjxEPkzsmAABds27a9M/PN65z9XQ/eDZ9gyQvAbBCfS7rNUb74a7ACrGpafuFLiZ38YIWUu9BoBWJkqapzVtpKoMP7o5Kbk5C3oLwAS2Yjb1yKkp5Ekk2istZIgdT76o7dBiZXvKd152Zqc/4emjEYD8qdZJw15GMql6dnTT9ZYSW2gD+gp/D2YPdLMuGT6IuAKCF3HcbACGxVD4g/gJsAMGsJ0OgK0X2axrp/UbWBBRhBlVPf9JYFw+hQFRmRc2hjCIi8TtR38Wj8B8Masvyk/40PKddy00zWDxwTDB2TmADvQUpikMJerG/stuVhEu3V4RRWUS4HoClRGPHqRmTfeTPbZJU6SQ+bv5X+dYZbpPehczuOBMVuQnekFHKbhqIl/hBETMAPMUoAMhswryB5sxVuf43B2vb1q7gST7xcsud8umNeAoGXOoVjlMBVFogSfAcQccSX5zcV0kgGvWlUoyfqaLLN8baOM8vMf2RYmE4NAE2mnJIKCeR9g77SkzfWijrXNMv6uImmyN6DAdrxRAiYIRHlQiguB4k+KJ8hYqdrzRVY5ShzkGcog7Nhube1F+QvlNBqlVIdJEXO4itwbKmRMOHzfJt2zwx6QH+zYGMfjMqTAb86BNGhpWIRLPIZd2tSN41ZmuHKGpi/y27oIzlT6B8tTfj51czLHsrbydGozCvAfRAX+J+KzgybTFvRBi9Co34Y83ImZJB9ycHVz8ga5bxKe8qKVNc56pY+iJjw84Ac+NXVUNnT5nweYk6gBfOQLrz8fQVqBs93416D8enzMQOwVlCt7FiZt4N6HqL837l+ZQAxRBiYQKDWtBMl55SMBfhe9bkEbV46LqS/U1elE+NspQBbb4bPIWOd2l45sMTdOcbFaqiAb/UrSfJJBeU9s0tbst/ATZSUH968IQLTm3FeqSyBFWJvZazc11eMybIFLmrFQRh/foj+mfurKGNtdjFrqHEbIHfYwADu2LzhX/2fSRFiNOvNOB4/uiqyV0BH9txKJK9Lt6D5D04LM/Gc4vjdX+pmeHvVl2DNGQrh59rs675umWHnFOVMe17l4Bgix0CPZuzvVjKMkP++XjRzMzFL3iMmV2s5N9ribLLJiK30DEO+nOUbIrOIQTTWgbJtBEWF63dNAmxshwu6vQn9ISEnEUxtIS48PVLoI8kVU3Ws8bSwa2ijOLEhXd6bE5dzEVPsFVO3ImkEZywqtFyu0tsD49jq42Z+GiBKttKzuRBpbpyA8BpQDLvLIGqy2T5Jo/zr5M6zr/WmerUfoNCVpasc6ULNwEPdMBEc4kIasMuCVFnlocsXtiCN59zwAwT9Dm88MpIdm3uqa1RlXMtDt9Z9wTKjqG8K1qr2IeQdF05pghWv2vvXqZy7308AtfADGsULRMx/CsRpDL61ZQnB7YNVprSAm2mFNFJyrle43h7qjqHTIJLWYtLmzclR8j1e2fenpJRzcr7+RdBkCai9YGFI+u2IgF6nHfbCnLbQtdDYhIxcbCDEIHRcmXPdPXDsMos7p/SzI1bFNkHFQquX5V58m9Vr1/Au+0VHuQID173wTWj21JtMJxJrTbzd1MBPoKuCsZH/4u0OBv4Mgce3jmnfl1XvctFeCmNFoQOqzvyA1nSR3iyPWGRcroDfF6dLgR6lW3yeHQj9GFkuPItv9mC4c/3mk8CsiCCtq+Rg9NWtZhyzlaoCQDhBWsDu4XsI2Lue7vpRWa5P7Pmxf3eIX6XxpBW9oPKrwV7uRCQQAPUdxUMTICOAaZvq5b3MoDyDVhEXTbOexI3n+Mc2wumxuIZsbDswPr5lnMJh03LybhkK6azwIzFGyix/iZkDiUK5swVLdOA/f6ZEyzpEQK1zREcu7LO3FpqivLl0G8ZDse5F0wrqavXwBnq1ZnosudZbtqrIFHewYAFQ+2v/LsNNXZtdqpTyB1YB0VAJCmzJHKB3Wg/rn2beaVU2DgY+9b2RHWegfa2WnvhPhN8USC1JC6cB6sVnHFf3TcidAVYl0Qo5q21fqUiKjIs6TO4U+GkimFbBPLNlQkCx/Pz4QZptLKqWIf24fdefqIcMXW+Jk2gKQdJBVZfEQsLYGfE4X75WrRScF0qy1Dv0hOIfW17nQmZkpW0yLuxQm6nsw2grQiPcd0WGdbJ4eaFK/fC8h6E9lfxtbSKU88kUFjTiRjZpm2l1KPwiul+ST5wZ1iIm3z0S1WCrYKKmuWvdo1DGITQPcftLsLEHHe8Lx3BpeoURPNJZk6L6D04QGEiNsL7G9X9mgQLMnmVAI84MA+hTIATayn16vLpUb7STAv0zFmucxDaFQ3tMlgfTwmBCaONLvsHcZxcDBpk59jK4CVPKtdiSSpY48jmaXuZZg48HYhsI5ncQgacXMSFUF9O+RqvR7PJNGiamFSB+zCmb1Y5jtPiew9LldxYbS2ouDHlVoKfe6CAuEJx1XSa/XaqQk8n9NNBIn7i/YfTzQcTrJp+5TkD66VA1H71fCObo7/nJBi28tFKkx10RabP7nLp15bLmnkIMN4Gfpp7rprCm8sDrGZPiszcIVVzz2cv8a22JNuMLLdkf/2BnbOXmQOPJ85PTJk1IG8HKtAMdy2shchctrmIk75lALE33o6gBdIbbnrI3EXmix5HIC/Y6o9Y9Fg4Qp97YI+AB8SnGy/UiyKogg1LSb/nf2853oTIa17ToWmt4vqDKhqehH3sYogEIFkGijq010Tg6cjXJs0U9gIWhJBV7RhDQUpmVcDDhWLbINznfoiV58craSNx7zZ8V2uyGHQvzPUXYo+6UG4g+wcpSiVziK+046BcM+ba93QdY3ffeg6V9PHmd2SDqejNcS44mSgRIKNrO+qHKvGE/h/fFGXUejqK7im9DlyLnjOpko3uDWXUeYUHoUp8BxmU7vescADK/rJEgk31i3Uwkrnn2eOZcGtzoLKy1KpAunczJWb0jR0ki/xa0w2C51QvMdxCJhy8QCEKL7soNJM2ppOJoOAVmiy6WwqdGM9dZnUtCue1/sZvkN5rHG1EdnUC5zAH+KEsqJiQeAdT8ztuhiCG2sLOLZSLweE3mT7Quz2CJt2FCs3jd+Us7eNh1bVp68gbDUoEiZWEbNE3eF6AkPiiX/cv218Afwz+ZBVvlMmBU9eBwvsJ47IvyAxtbZLjy7/yE48Vm6hlsa+EAjzh7d3/GtHoX0jhWZwSvnhIcBfcpRg41zSo0evNKtHjyJoaHsVwjN6jVppFT1INnPDSSX+KX9WEqbn8E5l5pSs48fbvomapu0qj5ysrDbHI9GGf4uPeif+53K/1ffWAaWasfcQnvkUv0aN3QjIN37hLwGBHJ+5C7x5NQ7ygE5qP1AK7LwoeIZzJvwX0ynORYk0ZHLVWkYK8/iQCSZfNkAR26tSMymBkICVTbF8H1JSPCKopif3App/QItQm7sBVZiQLw5QVwCLOW0p+hbFg+PEN3JW6vuo9rJ6VsAbFbMopfw/AXTFG8LCVpdftGEqgZZcNuTzlpi8LUTQVZ51OwqmxCryFBld2IisEBqW8jOPb7OQZ4WwpxjmpUcFtPmpThhcJumZIAJaBjtLBF4Vy5FKa8gK7r2JrRe5TppfOTd4FW6J7sqT+dJdVZj/RFKMGSKdHS0Voh4BP1ExcEtnDH2IP4w8XCd/ey4DjlIJOYqgWZswCaewbuk77UaSLPnaj+x50tBAvDzVnB1HqMbf7qJuvAAAAn1UbaRxXe+XdrfPhQP249ICTh3gLZbmTKOEAx5ESZA5oF9Ry4hS9xQgXGAtT5Rea4zw1MTzXxAOXwkRkxrJkR3zcTi5M/ReQffHDwpILHRGMvqgjYJP+XXQAEigsfT9hq/j4ga3d4USO71Whg98mfAOrl1KHZA7e3gaiETkx7vWiD+IK78arQIQ1Gp1NAfQQ5x0MD3Z9HY7eoDaTXAlCi2HUrCxlh1EA1n3hFEPhdeOq8QDzw4kRGpN6yF0IQvYH8BrQABZNokVp0vBW74+stA2wyG1KStY3EYo20oGkwdLyjugNDSctpLEL/aToKX8ZanTlJe6MGLgscBnyJsWTd5VTZQtUrEaE6r49K3uJJiSOvsTwsQq0iqD8E6lTJlo35bbdteu9LPW0cImyDdOFaWW49WfZFc2P5bvVS9o4/L9g09Am1R6aK1Tbz5lQbPdnYixgeqWBaEb5laGyU9tcBAc2LPQZFWK0p+adVARvEZc5YZpVmKo2osGgUSiLuB7A2nxqOSA+U6AAAAA"
LOGO_DSA = "data:image/webp;base64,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"


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ASTU CodeMentor AI",
    page_icon="assets/python.webp",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# =========================================================
# DESIGN SYSTEM — E-LEARNING INSPIRED
# =========================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --navy: #123b91;
    --blue: #2468dc;
    --cyan: #20c8df;
    --ink: #172b4d;
    --muted: #71809a;
    --line: #e7edf7;
    --surface: #ffffff;
    --canvas: #f6f9ff;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
}

h1, h2, h3, h4 {
    font-family: 'Space Grotesk', sans-serif !important;
    letter-spacing: -0.035em;
    color: var(--ink);
}

.stApp {
    background:
      radial-gradient(circle at 94% 2%, rgba(32,200,223,.11), transparent 22%),
      radial-gradient(circle at 2% 20%, rgba(36,104,220,.07), transparent 24%),
      var(--canvas);
    color: var(--ink);
}

[data-testid="stMainBlockContainer"] {
    max-width: 1450px;
    padding-top: 1.2rem;
    padding-bottom: 3rem;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #123b91 0%, #102b68 100%);
}
[data-testid="stSidebar"] * {
    color: #f4f8ff !important;
}

p, li, label {
    color: #52627d;
}

/* Top brand row */
.brand-name {
    color: #153c91;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.35rem;
    font-weight: 700;
    letter-spacing: -.04em;
}
.brand-mark {
    display: inline-flex;
    width: 38px;
    height: 38px;
    align-items: center;
    justify-content: center;
    margin-right: 9px;
    border-radius: 13px;
    color: white;
    background: linear-gradient(135deg, #245bd4, #20c8df);
    box-shadow: 0 7px 18px rgba(36,104,220,.23);
}

/* Hero */
.hero {
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    min-height: 355px;
    padding: 48px 52px;
    margin: 14px 0 30px;
    border-radius: 30px;
    color: white;
    background:
      radial-gradient(circle at 76% 38%, rgba(74,224,242,.38), transparent 22%),
      radial-gradient(circle at 91% 5%, rgba(39,199,222,.42), transparent 25%),
      linear-gradient(116deg, #173b9b 0%, #1768c9 58%, #17b9d2 100%);
    box-shadow: 0 22px 55px rgba(23,79,167,.20);
}
.hero:before {
    content: "";
    position: absolute;
    width: 360px;
    height: 360px;
    right: 8%;
    top: -190px;
    border: 1px solid rgba(255,255,255,.20);
    border-radius: 50%;
    box-shadow: 0 0 0 32px rgba(255,255,255,.045),
                0 0 0 70px rgba(255,255,255,.035);
}
.hero:after {
    content: "";
    position: absolute;
    width: 210px;
    height: 210px;
    right: -55px;
    bottom: -135px;
    border-radius: 50%;
    background: rgba(255,255,255,.10);
}
.hero-content {
    position: relative;
    z-index: 2;
    max-width: 690px;
}
.hero-kicker {
    display: inline-block;
    margin-bottom: 18px;
    padding: 7px 13px;
    border: 1px solid rgba(255,255,255,.25);
    border-radius: 999px;
    color: #c9f8ff;
    background: rgba(255,255,255,.10);
    font-size: 11px;
    font-weight: 800;
    letter-spacing: .14em;
}
.hero h1 {
    margin: 0 0 14px;
    color: white !important;
    font-size: clamp(2.35rem, 4vw, 3.6rem);
    line-height: 1.08;
    letter-spacing: -.06em;
}
.hero p {
    max-width: 620px;
    color: #e2f3ff !important;
    font-size: 1.03rem;
    line-height: 1.75;
}
.hero-art {
    position: absolute;
    z-index: 1;
    right: 8%;
    top: 50%;
    width: 235px;
    height: 235px;
    transform: translateY(-50%);
    display: flex;
    align-items: center;
    justify-content: center;
    border: 2px solid rgba(255,255,255,.68);
    border-radius: 50%;
    background: radial-gradient(circle, rgba(255,255,255,.24), rgba(255,255,255,.04) 68%);
    box-shadow: 0 0 0 16px rgba(255,255,255,.07), 0 0 0 35px rgba(255,255,255,.035);
}
.hero-art-inner {
    width: 155px;
    height: 155px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 50%;
    background: linear-gradient(145deg, rgba(255,255,255,.34), rgba(255,255,255,.09));
    font-size: 82px;
    filter: drop-shadow(0 12px 10px rgba(4,25,79,.2));
}
.hero-dot {
    position: absolute;
    border-radius: 50%;
    background: #8cf3f4;
    box-shadow: 0 4px 14px rgba(0,0,0,.12);
}
.dot-one { width: 17px; height: 17px; right: 29%; top: 19%; }
.dot-two { width: 11px; height: 11px; right: 5%; top: 42%; }
.dot-three { width: 22px; height: 22px; right: 25%; bottom: 12%; }

/* Section headings and cards */
.section-heading {
    margin: 25px 0 4px;
    color: #18396f;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.55rem;
    font-weight: 700;
    letter-spacing: -.04em;
}
.section-subtitle {
    margin-bottom: 17px;
    color: #7b89a1;
    font-size: .93rem;
}
.feature-card, .course-card, .panel-card {
    height: 100%;
    padding: 23px;
    border: 1px solid #e6edf8;
    border-radius: 21px;
    background: rgba(255,255,255,.96);
    box-shadow: 0 8px 26px rgba(35,70,125,.055);
    transition: transform .2s ease, box-shadow .2s ease;
}
.feature-card:hover, .course-card:hover {
    transform: translateY(-3px);
    box-shadow: 0 16px 35px rgba(35,90,165,.10);
}
.card-icon {
    display: inline-flex;
    width: 54px;
    height: 54px;
    align-items: center;
    justify-content: center;
    margin-bottom: 15px;
    border-radius: 17px;
    background: linear-gradient(145deg, #eaf1ff, #e4fbff);
    font-size: 27px;
}
.course-icon {
    display: inline-flex;
    width: 58px;
    height: 58px;
    align-items: center;
    justify-content: center;
    margin-bottom: 15px;
    border-radius: 17px;
    color: white;
    background: linear-gradient(145deg, #356be0, #21c5dc);
    font-size: 28px;
    box-shadow: 0 8px 17px rgba(38,113,205,.18);
}
.course-icon img { width: 100%; height: 100%; object-fit: contain; display: block; }

.course-tag {
    margin-bottom: 7px;
    color: #2a8cc4;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: .13em;
}
.feature-card h3, .course-card h3, .panel-card h3 {
    margin: 0 0 8px;
    color: #193866;
    font-size: 1.15rem;
}
.feature-card p, .course-card p, .panel-card p {
    margin: 0;
    color: #78869d;
    font-size: .9rem;
    line-height: 1.65;
}
.mini-feature {
    padding: 15px 17px;
    border: 1px solid #e6edf8;
    border-radius: 16px;
    background: white;
}
.mini-feature strong {
    display: block;
    color: #1d4a91;
    font-size: 1.02rem;
}
.mini-feature span {
    color: #8794a9;
    font-size: .78rem;
}

/* Buttons */
div.stButton > button, [data-testid="stFormSubmitButton"] button {
    min-height: 45px;
    border: 0 !important;
    border-radius: 12px !important;
    font-weight: 700 !important;
    transition: transform .15s ease, box-shadow .15s ease;
}
div.stButton > button[kind="primary"],
[data-testid="stFormSubmitButton"] button[kind="primary"] {
    color: white !important;
    background: linear-gradient(105deg, #285ed5, #19b8d2) !important;
}
div.stButton > button[kind="secondary"] {
    color: #24539c !important;
    border: 1px solid #dce7f7 !important;
    background: white !important;
}
div.stButton > button:hover, [data-testid="stFormSubmitButton"] button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 18px rgba(35,96,185,.15);
}

/* Forms and inputs */
div[data-testid="stForm"] {
    padding: 24px;
    border: 1px solid #e5edf8;
    border-radius: 20px;
    background: white;
    box-shadow: 0 8px 25px rgba(35,70,125,.045);
}
[data-testid="stTextArea"] textarea,
[data-testid="stTextInput"] input,
[data-baseweb="select"] > div {
    color: #203553 !important;
    border-color: #dce5f2 !important;
    border-radius: 12px !important;
    background: white !important;
}
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
[data-testid="stTextArea"] label,
[data-testid="stTextInput"] label {
    color: #29456d !important;
    font-weight: 700 !important;
}
[data-testid="stTextArea"] textarea::placeholder,
[data-testid="stTextInput"] input::placeholder {
    color: #9aa7b9 !important;
}
[data-testid="stMetric"] {
    padding: 17px;
    border: 1px solid #e5edf8;
    border-radius: 17px;
    background: white;
    box-shadow: 0 6px 20px rgba(35,70,125,.04);
}
[data-testid="stAlert"], [data-testid="stExpander"] {
    border-radius: 14px !important;
}
[data-testid="stExpander"] {
    border: 1px solid #e5edf8 !important;
    background: white;
}
hr { border-color: #e7edf7; }
.footer {
    margin-top: 42px;
    padding: 22px 0 8px;
    border-top: 1px solid #e6edf7;
    color: #94a0b2;
    text-align: center;
    font-size: 12px;
}
@media (max-width: 850px) {
    .hero { padding: 35px 27px; min-height: 300px; }
    .hero-art { opacity: .22; right: -35px; }
    .hero h1 { font-size: 2.35rem; }
}
/* AI Agent Chat Input Visibility Fix */
[data-testid="stChatInput"] textarea {
    color: #1e293b !important;
    -webkit-text-fill-color: #1e293b !important;
    caret-color: #2563eb !important;
    background-color: #ffffff !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #64748b !important;
    -webkit-text-fill-color: #64748b !important;
    opacity: 1 !important;
}

[data-testid="stChatInput"] {
    background-color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# SESSION STATE
# =========================================================

DEFAULTS = {
    "page": "Home",
    "subject": "dsa",
    "exam_data": None,
    "exam_result": None,
    "learning_answer": None,
    "learning_sources": [],
    "exam_answers": {},
    "agent_history": [],
    "agent_error": None,
}
for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# COURSE DATA
# =========================================================

SUBJECTS = {
    "Python": "python",
    "C++": "cpp",
    "Data Structures & Algorithms": "dsa",
}

SUBJECT_INFO = {
    "Python": {
        "image": LOGO_PYTHON,
        "description": "Learn programming fundamentals, functions, data types, and problem solving.",
        "tag": "PROGRAMMING",
    },
    "C++": {
        "image": LOGO_CPP,
        "description": "Explore object-oriented programming, pointers, arrays, and memory concepts.",
        "tag": "PROGRAMMING",
    },
    "Data Structures & Algorithms": {
        "image": LOGO_DSA,
        "description": "Understand algorithms, searching, sorting, complexity, and data structures.",
        "tag": "COMPUTATIONAL THINKING",
    },
}


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def show_sources(sources):
    """Display retrieved course-material references when available."""
    if not sources:
        return

    with st.expander("View course-material sources"):
        for index, source in enumerate(sources, start=1):
            if isinstance(source, dict):
                filename = (
                    source.get("file_name")
                    or source.get("source_file")
                    or source.get("file")
                    or "Course material"
                )
                page = source.get("page_label") or source.get("page") or source.get("slide")
                source_text = source.get("text") or source.get("content") or ""
                st.markdown(f"**{index}. {filename}**")
                if page:
                    st.caption(f"Page / slide: {page}")
                if source_text:
                    st.caption(str(source_text)[:500])
            else:
                st.write(f"{index}. {source}")


def smart_call(function, values, positional_values=None):
    """Call a project function using the parameter names it actually defines."""
    signature = inspect.signature(function)
    kwargs = {}
    has_kwargs = False

    aliases = {
        "subject": ["subject"],
        "topic": ["topic", "question_topic"],
        "count": ["count", "num_questions", "number_of_questions", "n_questions"],
        "question_type": ["question_type", "question_types", "exam_type", "types"],
        "top_k": ["top_k"],
        "exam": ["exam", "exam_data", "questions"],
        "answers": ["answers", "user_answers", "student_answers", "responses"],
    }

    for parameter_name, parameter in signature.parameters.items():
        if parameter.kind == inspect.Parameter.VAR_KEYWORD:
            has_kwargs = True
            continue

        normalized = parameter_name.lower()
        for semantic_name, possible_names in aliases.items():
            if normalized in possible_names and semantic_name in values:
                kwargs[parameter_name] = values[semantic_name]
                break

    if has_kwargs:
        for key, value in values.items():
            kwargs.setdefault(key, value)

    try:
        return function(**kwargs)
    except TypeError:
        if positional_values is not None:
            return function(*positional_values)
        raise


def get_exam_questions(exam_data):
    """Extract questions from common exam result structures."""
    if isinstance(exam_data, dict):
        exam = exam_data.get("exam", exam_data)
        if isinstance(exam, dict):
            return exam.get("questions", [])
    return []


def get_question_value(question, *keys, default=None):
    if not isinstance(question, dict):
        return default
    for key in keys:
        if question.get(key) is not None:
            return question[key]
    return default


def normalize_options(options):
    if isinstance(options, dict):
        return [(str(key), str(value)) for key, value in options.items()]

    if isinstance(options, list):
        result = []
        for index, option in enumerate(options):
            letter = chr(65 + index)
            if isinstance(option, dict):
                key = option.get("label", option.get("key", letter))
                value = option.get("text", option.get("value", str(option)))
                result.append((str(key), str(value)))
            else:
                result.append((letter, str(option)))
        return result

    return []


def current_subject_label():
    return next(
        (name for name, code in SUBJECTS.items() if code == st.session_state.subject),
        "Data Structures & Algorithms",
    )


def navigate(page):
    st.session_state.page = page
    st.rerun()


# =========================================================
# TOP NAVIGATION
# =========================================================

nav_left, nav_mid, nav_right = st.columns([2.2, 5.6, 2.2], vertical_alignment="center")

with nav_left:
    st.markdown(
        '<div class="brand-name"><span class="brand-mark">✦</span>ASTU CodeMentor AI</div>',
        unsafe_allow_html=True,
    )

with nav_mid:
    nav_cols = st.columns(4)
    nav_pages = ["Home", "Learning Mode", "Examination Mode", "AI Agent"]
    for col, page in zip(nav_cols, nav_pages):
        with col:
            button_label = {
                "Home": "⌂  Home",
                "Learning Mode": "👨🏼‍🎓  Learning",
                "Examination Mode": "⏱️ Examination",
                "AI Agent": "🧑🏼‍💻  AI Agent",
            }[page]
            if st.button(
                button_label,
                key=f"topnav_{page}",
                use_container_width=True,
                type="primary" if st.session_state.page == page else "secondary",
            ):
                navigate(page)

with nav_right:
    course_names = list(SUBJECTS.keys())
    selected_course = st.selectbox(
        "Course",
        course_names,
        index=course_names.index(current_subject_label()),
        label_visibility="collapsed",
        key="top_course_selector",
    )
    if SUBJECTS[selected_course] != st.session_state.subject:
        st.session_state.subject = SUBJECTS[selected_course]
        st.rerun()


# =========================================================
# HOME PAGE
# =========================================================

if st.session_state.page == "Home":

    st.markdown("""
    <section class="hero">
      <div class="hero-content">
        <div class="hero-kicker">YOUR SMART ACADEMIC COMPANION</div>
        <h1>Learn smarter.<br>Build your future.</h1>
        <p>
          Your AI-powered learning companion for Python, C++, and
          Data Structures & Algorithms. Understand concepts, practice
          with confidence, and learn from your ASTU course materials.
        </p>
      </div>
      <div class="hero-art">
        <div class="hero-art-inner">ASTU</div>
      </div>
      <span class="hero-dot dot-one"></span>
      <span class="hero-dot dot-two"></span>
      <span class="hero-dot dot-three"></span>
    </section>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Everything you need to learn</div>'
        '<div class="section-subtitle">A focused learning space designed for ASTU students.</div>',
        unsafe_allow_html=True,
    )

    feature_cols = st.columns(2, gap="large")
    with feature_cols[0]:
        st.markdown("""
        <div class="feature-card">
          <div class="card-icon">AI</div>
          <h3>AI Learning Assistant</h3>
          <p>Ask questions, explore difficult concepts, understand code step by step,
          and get explanations grounded in your course materials.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Start learning  →", key="home_learning", type="primary", use_container_width=True):
            navigate("Learning Mode")

    with feature_cols[1]:
        st.markdown("""
        <div class="feature-card">
          <div class="card-icon">EXAM</div>
          <h3>Practice Examination</h3>
          <p>Generate practice exams, answer questions, receive grades,
          and review explanations to identify what to study next.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Explore examinations  →", key="home_exam", use_container_width=True):
            navigate("Examination Mode")

    st.markdown(
        '<div class="section-heading">Explore your courses</div>'
        '<div class="section-subtitle">Choose a subject and start building your skills.</div>',
        unsafe_allow_html=True,
    )

    course_columns = st.columns(3, gap="large")
    for column, (name, details) in zip(course_columns, SUBJECT_INFO.items()):
        with column:
            st.markdown(f"""
            <div class="course-card">
              <div class="course-icon"><img src="{details['image']}" alt="{name} logo"></div>
              <div class="course-tag">{details['tag']}</div>
              <h3>{name}</h3>
              <p>{details['description']}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button(f"Study {name}  →", key=f"course_{name}", use_container_width=True):
                st.session_state.subject = SUBJECTS[name]
                navigate("Learning Mode")

    st.markdown(
        '<div class="section-heading">Your learning toolkit</div>',
        unsafe_allow_html=True,
    )
    tool_cols = st.columns(3, gap="medium")
    tool_data = [
        ("01", "Course-based answers", "Learn with references from your course materials."),
        ("02", "Step-by-step guidance", "Break challenging programming ideas into clear steps."),
        ("03", "Practice and feedback", "Use generated examinations to check your understanding."),
    ]
    for col, (icon, title, description) in zip(tool_cols, tool_data):
        with col:
            st.markdown(f"""
            <div class="mini-feature">
              <div style="font-size:23px;margin-bottom:8px;">{icon}</div>
              <strong>{title}</strong>
              <span>{description}</span>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("""
    <div class="footer">
      ASTU CodeMentor AI · Learn • Practice • Progress
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# LEARNING MODE
# =========================================================

elif st.session_state.page == "Learning Mode":

    subject_label = current_subject_label()

    st.markdown("""
    <section class="hero" style="min-height:245px;padding-top:38px;padding-bottom:38px;">
      <div class="hero-content">
        <div class="hero-kicker">AI-POWERED STUDY SPACE</div>
        <h1 style="font-size:2.7rem;">Let's learn something<br>new today.</h1>
        <p>Ask a question and get a clear explanation supported by your course materials.</p>
      </div>
      <div class="hero-art" style="width:175px;height:175px;right:11%;">
        <div class="hero-art-inner" style="width:115px;height:115px;font-size:58px;">💡</div>
      </div>
    </section>
    """, unsafe_allow_html=True)

    info_col1, info_col2, info_col3 = st.columns(3)
    with info_col1:
        st.markdown(f'<div class="mini-feature"><strong>{subject_label}</strong><span>Selected course</span></div>', unsafe_allow_html=True)
    with info_col2:
        st.markdown('<div class="mini-feature"><strong>AI Tutor</strong><span>Personalized explanations</span></div>', unsafe_allow_html=True)
    with info_col3:
        st.markdown('<div class="mini-feature"><strong>Course grounded</strong><span>References when available</span></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-heading">Ask your AI learning assistant</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Describe the topic or programming problem you want to understand.</div>',
        unsafe_allow_html=True,
    )

    with st.form("learning_form"):
        question = st.text_area(
            "What would you like to learn?",
            placeholder="Example: Explain binary search step by step with an example and analyze its time complexity.",
            height=145,
        )
        top_k = st.slider(
            "Number of course-material references",
            min_value=3,
            max_value=10,
            value=5,
        )
        submitted = st.form_submit_button(
            "✨  Generate explanation",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        if not question.strip():
            st.warning("Please enter a question first.")
        else:
            with st.spinner("Searching your course materials and preparing an explanation..."):
                try:
                    response = ask_learning(
                        question=question.strip(),
                        subject=st.session_state.subject,
                        top_k=top_k,
                    )

                    if not response.get("success"):
                        raise RuntimeError(response.get("detail", "Learning request failed."))

                    result = response.get("result", {})
                    if isinstance(result, dict):
                        answer = result.get("answer", result.get("response", str(result)))
                        sources = result.get("sources", [])
                    else:
                        answer = str(result)
                        sources = []

                    st.session_state.learning_answer = answer
                    st.session_state.learning_sources = sources

                except Exception as error:
                    st.error(f"Unable to generate the explanation: {error}")

    if st.session_state.get("learning_answer"):
        st.markdown('<div class="section-heading">CodeMentor\'s explanation</div>', unsafe_allow_html=True)
        with st.container(border=True):
            st.markdown(st.session_state.learning_answer)
        show_sources(st.session_state.get("learning_sources", []))

    st.markdown("""
    <div class="footer">
      Keep asking questions. Every concept starts with curiosity.
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# EXAMINATION MODE
# =========================================================

elif st.session_state.page == "Examination Mode":

    subject_label = current_subject_label()

    st.markdown("""
    <section class="hero" style="min-height:245px;padding-top:38px;padding-bottom:38px;">
      <div class="hero-content">
        <div class="hero-kicker">PRACTICE • TEST • IMPROVE</div>
        <h1 style="font-size:2.7rem;">Prepare with<br>confidence.</h1>
        <p>Create a practice examination, submit your answers, and review your performance.</p>
      </div>
      <div class="hero-art" style="width:175px;height:175px;right:11%;">
        <div class="hero-art-inner" style="width:115px;height:115px;font-size:26px;">EXAM</div>
      </div>
    </section>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-heading">Build your practice examination</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-subtitle">Choose a topic and customize the practice questions.</div>',
        unsafe_allow_html=True,
    )

    with st.form("exam_generation_form"):
        topic = st.text_input(
            "Examination topic",
            placeholder="Example: Binary Search and Sequential Search",
        )

        col1, col2 = st.columns(2)
        with col1:
            count = st.selectbox("Number of questions", [5, 10, 15, 20], index=0)
        with col2:
            question_type = st.selectbox(
                "Question type",
                ["mixed", "mcq", "true_false", "short_answer", "code_tracing"],
            )

        generate_button = st.form_submit_button(
            "Generate examination",
            type="primary",
            use_container_width=True,
        )

    if generate_button:
        if not topic.strip():
            st.warning("Please enter an examination topic.")
        else:
            with st.spinner("Preparing your examination from course materials..."):
                try:
                    response = generate_exam_api(
                        subject=st.session_state.subject,
                        topic=topic.strip(),
                        count=count,
                        question_type=question_type,
                        top_k=5,
                    )

                    if not response.get("success"):
                        raise RuntimeError(response.get("detail", "Exam generation failed."))

                    generated = response.get("exam")
                    if not generated:
                        raise RuntimeError("The API returned an empty examination.")

                    st.session_state.exam_data = generated
                    st.session_state.exam_result = None
                    st.session_state.exam_answers = {}
                    st.success("Your examination has been generated!")

                except Exception as error:
                    st.error(f"Examination generation failed: {error}")

    exam_data = st.session_state.exam_data

    if exam_data:
        questions = get_exam_questions(exam_data)

        if not questions:
            st.warning("The generated result did not contain a readable question list.")
            st.json(exam_data)
        else:
            exam_object = exam_data.get("exam", exam_data) if isinstance(exam_data, dict) else {}
            exam_title = (
                exam_object.get("title", "Practice Examination")
                if isinstance(exam_object, dict)
                else "Practice Examination"
            )

            st.markdown("---")
            st.markdown(f'<div class="section-heading">{exam_title}</div>', unsafe_allow_html=True)
            st.caption(f"{len(questions)} questions  ·  {subject_label}")

            if st.session_state.exam_result is None:
                with st.form("exam_answer_form"):
                    answers = {}

                    for index, question in enumerate(questions):
                        question_text = get_question_value(
                            question,
                            "question",
                            "text",
                            "prompt",
                            default=f"Question {index + 1}",
                        )

                        question_type_value = str(
                            get_question_value(question, "type", "question_type", default="")
                        ).lower()

                        question_id = str(
                            get_question_value(question, "question_id", "id", default=index)
                        )

                       
                        st.markdown(
                            f"""
                            <div style="
                                background-color: #1e293b;
                                padding: 16px 20px;
                                border-radius: 12px 12px 0 0;
                                border-left: 4px solid #38bdf8;
                                margin-top: 20px;
                            ">
                                <h3 style="color: #f8fafc; margin: 0;">
                                    Question {index + 1}
                                </h3>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                        st.markdown(question_text)

                        code_snippet = get_question_value(
                            question,
                            "code",
                            "code_snippet",
                            "snippet",
                            default="",
                        )

                        if code_snippet and str(code_snippet).strip():
                            subject = str(
                                st.session_state.get("subject", "")
                            ).lower()

                            language = (
                                "python"
                                if "python" in subject
                                else "cpp"
                                if "c++" in subject or "cpp" in subject
                                else "text"
                            )

                            st.code(str(code_snippet), language=language)

                        options = normalize_options(
                            get_question_value(question, "options", default=None)
                        )

                        if options:
                            selected = st.radio(
                                "Choose your answer",
                                options,
                                format_func=lambda item: f"{item[0]}. {item[1]}",
                                key=f"answer_{question_id}",
                                index=None,
                            )
                            answers[question_id] = selected[0] if selected else ""

                        elif "true_false" in question_type_value or "true/false" in question_type_value:
                            answers[question_id] = st.radio(
                                "Choose your answer",
                                ["True", "False"],
                                key=f"answer_{question_id}",
                                index=None,
                            )
                        else:
                            answers[question_id] = st.text_area(
                                "Your answer",
                                key=f"answer_{question_id}",
                                height=90,
                            )

                        st.markdown("---")


                    submitted_exam = st.form_submit_button(
                        "Submit examination",
                        type="primary",
                        use_container_width=True,
                    )

                if submitted_exam:
                    try:
                        prepared_answers = {
                            str(get_question_value(q, "question_id", "id", default=i)): answers[
                                str(get_question_value(q, "question_id", "id", default=i))
                            ]
                            for i, q in enumerate(questions)
                        }

                        response = grade_exam_api(
                            exam=exam_data.get("exam", exam_data)
                            if isinstance(exam_data, dict)
                            else exam_data,
                            answers=prepared_answers,
                        )

                        if not response.get("success"):
                            raise RuntimeError(response.get("detail", "Exam grading failed."))

                        grading = response.get("result")
                        if grading is None:
                            raise RuntimeError("The API returned an empty grading result.")

                        st.session_state.exam_result = grading
                        st.rerun()

                    except Exception as error:
                        st.error(f"Unable to grade your examination: {error}")

            else:
                result = st.session_state.exam_result

                st.markdown('<div class="section-heading">Your examination results</div>', unsafe_allow_html=True)

                if isinstance(result, dict):
                    score = result.get("earned_marks", result.get("score", 0))
                    percentage = result.get("percentage", 0)
                    total = result.get("total_marks", 0)

                    col1, col2, col3 = st.columns(3)
                    col1.metric("Score", score)
                    col2.metric("Total marks", total)
                    col3.metric("Percentage", f"{percentage}%")

                  
                    if isinstance(percentage, (int, float)):
                        if percentage >= 80:
                            st.markdown(
                                """
                                <div style="
                                    background-color: #14532d;
                                    padding: 16px;
                                    border-radius: 10px;
                                    border-left: 5px solid #22c55e;
                                    color: white;
                                ">
                                    <h3 style="margin: 0;">Excellent work!</h3>
                                    <p style="margin: 6px 0 0 0;">
                                        You have demonstrated strong understanding. Keep it up!
                                    </p>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
                        elif percentage >= 50:
                            st.markdown(
                                """
                                <div style="
                                    background-color: #713f12;
                                    padding: 16px;
                                    border-radius: 10px;
                                    border-left: 5px solid #eab308;
                                    color: white;
                                ">
                                    <h3 style="margin: 0;">Good effort!</h3>
                                    <p style="margin: 6px 0 0 0;">
                                        Review the explanations to strengthen your understanding.
                                    </p>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
                        else:
                            st.markdown(
                                """
                                <div style="
                                    background-color: #7f1d1d;
                                    padding: 16px;
                                    border-radius: 10px;
                                    border-left: 5px solid #ef4444;
                                    color: white;
                                ">
                                    <h3 style="margin: 0;">Keep practicing!</h3>
                                    <p style="margin: 6px 0 0 0;">
                                        Review the topics and try again. Every attempt is a learning opportunity.
                                    </p>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )

                    details = result.get("results", result.get("details", []))
                    if details:
                        st.markdown("#### Review your answers")
                        for index, item in enumerate(details, start=1):
                            if not isinstance(item, dict):
                                continue

                            is_correct = item.get("correct", False)
                            label = "✅ Correct" if is_correct else "❌ Incorrect"

                            with st.expander(f"Question {index} — {label}"):
                                st.write(item.get("question", ""))
                                st.write("**Your answer:**", item.get("submitted_answer", ""))
                                st.write("**Correct answer:**", item.get("correct_answer", ""))
                                st.write("**Explanation:**", item.get("explanation", ""))
                                st.write(f"Marks awarded: {item.get('marks_awarded', 0)}")
                    else:
                        st.json(result)
                else:
                    st.write(result)

                if st.button("🔄  Start a new examination", type="primary"):
                    st.session_state.exam_data = None
                    st.session_state.exam_result = None
                    st.session_state.exam_answers = {}
                    st.rerun()

    st.markdown("""
    <div class="footer">
      Practice consistently. Understand deeply. Improve continuously.
    </div>
    """, unsafe_allow_html=True)
# =========================================================
# EXAMINATION MODE
# =========================================================
elif st.session_state.page == "AI Agent":

    subject_label = current_subject_label()

    st.markdown("""
    <section class="hero" style="min-height:220px;padding-top:35px;padding-bottom:35px;">
      <div class="hero-content">
        <div class="hero-kicker">YOUR INTELLIGENT STUDY ASSISTANT</div>
        <h1 style="font-size:2.7rem;">Meet your AI Agent.</h1>
        <p>Ask questions, explore concepts, and get answers grounded in your ASTU course materials.</p>
      </div>
    </section>
    """, unsafe_allow_html=True)

    st.markdown("### AI Agent Chat")

    st.caption(
        f"Currently studying: **{subject_label}** · "
        "The agent can search your course materials when answering."
    )

    top_left, top_right = st.columns([5, 1])

    with top_left:
        st.markdown("#### Conversation")

    with top_right:
        if st.button("🗑️ Clear", use_container_width=True):
            st.session_state.agent_history = []
            st.session_state.agent_error = None
            st.rerun()

    # Display previous messages
    for message in st.session_state.agent_history:

        role = message.get("role", "assistant")
        content = message.get("content", "")

        with st.chat_message(role):
            st.markdown(content)

            # Show the tools used by the agent
            tool_trace = message.get("tool_trace", [])

            if tool_trace:
                with st.expander("🔎 Agent activity"):
                    for activity in tool_trace:
                        st.markdown(
                            f"**Tool:** `{activity.get('tool', 'Unknown')}`"
                        )
                        st.markdown(
                            f"**Status:** {activity.get('status', 'Unknown')}"
                        )
                        st.caption(activity.get("summary", ""))

    # Display errors, if any
    if st.session_state.agent_error:
        st.error(st.session_state.agent_error)

    # Chat input
    prompt = st.chat_input(
        "Ask your AI Agent about Python, C++, or DSA..."
    )

    if prompt:

        # Preserve previous conversation for the agent
        previous_history = [
            {
                "role": item.get("role"),
                "content": item.get("content", ""),
            }
            for item in st.session_state.agent_history
        ]

        # Display and store the user's new message
        st.session_state.agent_history.append({
            "role": "user",
            "content": prompt,
        })

        st.session_state.agent_error = None

        try:
            with st.spinner("AI Agent is thinking..."):

                response = agent_chat(
                    message=prompt,
                    subject=st.session_state.subject,
                    conversation_history=previous_history,
                )

            if not response.get("success"):
                raise RuntimeError(
                    response.get("detail", "The AI Agent request failed.")
                )

            result = response.get("result", {})

            answer = result.get(
                "answer",
                "The agent did not return an answer."
            )

            st.session_state.agent_history.append({
                "role": "assistant",
                "content": answer,
                "tool_trace": result.get("tool_trace", []),
            })

        except Exception as exc:
            st.session_state.agent_error = str(exc)

        st.rerun()
    st.markdown("""
    <div class="footer">
      Practice consistently. Understand deeply. Improve continuously.
    </div>
    """, unsafe_allow_html=True)
