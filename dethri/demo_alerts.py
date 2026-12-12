"""Demo transaction alert feed for the landing and sign-in pages."""

_RAW_DEMO_CSV = """DEMO001,Chinedu Okafor,Nigeria,Starter Monthly,5000,USDT,Swap,203.46,Completed,FICTIONAL_DEMO
DEMO002,Amina Bello,Nigeria,Starter Monthly,5000,ETH,Withdrawal,0.4068,Completed,FICTIONAL_DEMO
DEMO003,Tunde Adeyemi,Nigeria,Starter Monthly,5000,ETH,Deposit,0.2262,Failed,FICTIONAL_DEMO
DEMO004,Ngozi Eze,Nigeria,Starter Monthly,5000,USDT,Swap,278.8,Pending,FICTIONAL_DEMO
DEMO005,Ibrahim Musa,Nigeria,Premium Monthly,50000,USDT,Deposit,86.41,Pending,FICTIONAL_DEMO
DEMO006,Kwame Mensah,Ghana,Starter Monthly,5000,ETH,Withdrawal,0.0676,Failed,FICTIONAL_DEMO
DEMO007,Ama Boateng,Ghana,Premium Monthly,50000,ETH,Swap,0.0414,Completed,FICTIONAL_DEMO
DEMO008,Kofi Asare,Ghana,Growth Monthly,20000,BTC,Deposit,0.009565,Completed,FICTIONAL_DEMO
DEMO009,Abena Owusu,Ghana,Premium Monthly,50000,USDT,Withdrawal,175.51,Completed,FICTIONAL_DEMO
DEMO010,Yaw Osei,Ghana,Starter Monthly,5000,ETH,Swap,0.3725,Completed,FICTIONAL_DEMO
DEMO011,Thabo Nkosi,South Africa,Premium Monthly,50000,ETH,Swap,0.6158,Failed,FICTIONAL_DEMO
DEMO012,Lerato Dlamini,South Africa,Starter Monthly,5000,USDT,Deposit,326.92,Completed,FICTIONAL_DEMO
DEMO013,Sipho Mokoena,South Africa,Premium Monthly,50000,USDT,Swap,322.55,Pending,FICTIONAL_DEMO
DEMO014,Naledi Khumalo,South Africa,Premium Monthly,50000,USDT,Deposit,435.79,Failed,FICTIONAL_DEMO
DEMO015,Zanele Ndlovu,South Africa,Elite Monthly,100000,BTC,Deposit,0.002364,Completed,FICTIONAL_DEMO
DEMO016,Daniel Mwangi,Kenya,Starter Monthly,5000,USDT,Swap,635.74,Completed,FICTIONAL_DEMO
DEMO017,Wanjiku Kamau,Kenya,Elite Monthly,100000,ETH,Withdrawal,0.7542,Failed,FICTIONAL_DEMO
DEMO018,Brian Otieno,Kenya,Starter Monthly,5000,ETH,Swap,0.2383,Completed,FICTIONAL_DEMO
DEMO019,Faith Achieng,Kenya,Growth Monthly,20000,BTC,Deposit,0.019073,Completed,FICTIONAL_DEMO
DEMO020,Kevin Kiptoo,Kenya,Starter Monthly,5000,ETH,Withdrawal,0.6112,Failed,FICTIONAL_DEMO
DEMO021,Moses Okello,Uganda,Starter Monthly,5000,ETH,Withdrawal,0.7036,Pending,FICTIONAL_DEMO
DEMO022,Sarah Namusoke,Uganda,Premium Monthly,50000,USDT,Deposit,703.63,Completed,FICTIONAL_DEMO
DEMO023,Peter Kato,Uganda,Elite Monthly,100000,USDT,Swap,111.43,Completed,FICTIONAL_DEMO
DEMO024,Grace Atim,Uganda,Premium Monthly,50000,ETH,Swap,0.6054,Pending,FICTIONAL_DEMO
DEMO025,David Ssemanda,Uganda,Growth Monthly,20000,ETH,Withdrawal,0.3533,Pending,FICTIONAL_DEMO
DEMO026,Jean-Pierre Niyonzima,Rwanda,Elite Monthly,100000,USDT,Deposit,60.58,Completed,FICTIONAL_DEMO
DEMO027,Aline Mukamana,Rwanda,Growth Monthly,20000,USDT,Deposit,190.86,Completed,FICTIONAL_DEMO
DEMO028,Eric Habimana,Rwanda,Starter Monthly,5000,ETH,Deposit,0.1102,Completed,FICTIONAL_DEMO
DEMO029,Diane Uwase,Rwanda,Elite Monthly,100000,USDT,Withdrawal,160.42,Pending,FICTIONAL_DEMO
DEMO030,Samuel Nkurunziza,Rwanda,Elite Monthly,100000,BTC,Withdrawal,0.024606,Completed,FICTIONAL_DEMO
DEMO031,John Smith,United States,Elite Monthly,100000,ETH,Withdrawal,0.3616,Completed,FICTIONAL_DEMO
DEMO032,Olivia Carter,United States,Elite Monthly,100000,USDT,Withdrawal,207.35,Pending,FICTIONAL_DEMO
DEMO033,Ethan Brooks,United States,Starter Monthly,5000,USDT,Swap,670.46,Failed,FICTIONAL_DEMO
DEMO034,Mia Bennett,United States,Growth Monthly,20000,USDT,Withdrawal,390.27,Pending,FICTIONAL_DEMO
DEMO035,Noah Parker,United States,Growth Monthly,20000,BTC,Deposit,0.019623,Pending,FICTIONAL_DEMO
DEMO036,Oliver Thompson,United Kingdom,Elite Monthly,100000,ETH,Swap,0.156,Failed,FICTIONAL_DEMO
DEMO037,Amelia Clarke,United Kingdom,Growth Monthly,20000,USDT,Swap,58.16,Failed,FICTIONAL_DEMO
DEMO038,Harry Wilson,United Kingdom,Elite Monthly,100000,ETH,Swap,0.6818,Completed,FICTIONAL_DEMO
DEMO039,Isla Morgan,United Kingdom,Starter Monthly,5000,ETH,Deposit,0.4579,Completed,FICTIONAL_DEMO
DEMO040,Jack Turner,United Kingdom,Starter Monthly,5000,ETH,Deposit,0.2565,Pending,FICTIONAL_DEMO
DEMO041,Liam Martin,Canada,Premium Monthly,50000,USDT,Swap,198.56,Completed,FICTIONAL_DEMO
DEMO042,Charlotte Roy,Canada,Premium Monthly,50000,BTC,Withdrawal,0.015567,Completed,FICTIONAL_DEMO
DEMO043,Noah Campbell,Canada,Starter Monthly,5000,USDT,Swap,409.65,Completed,FICTIONAL_DEMO
DEMO044,Emma Wilson,Canada,Starter Monthly,5000,USDT,Withdrawal,134.62,Completed,FICTIONAL_DEMO
DEMO045,Lucas Tremblay,Canada,Starter Monthly,5000,ETH,Swap,0.7031,Completed,FICTIONAL_DEMO
DEMO046,Lukas Müller,Germany,Premium Monthly,50000,USDT,Deposit,132.8,Failed,FICTIONAL_DEMO
DEMO047,Mia Schneider,Germany,Premium Monthly,50000,USDT,Swap,409.27,Completed,FICTIONAL_DEMO
DEMO048,Leon Fischer,Germany,Starter Monthly,5000,USDT,Swap,665.18,Pending,FICTIONAL_DEMO
DEMO049,Hannah Weber,Germany,Growth Monthly,20000,ETH,Withdrawal,0.345,Completed,FICTIONAL_DEMO
DEMO050,Felix Wagner,Germany,Starter Monthly,5000,USDT,Deposit,441.02,Completed,FICTIONAL_DEMO
DEMO051,Pierre Dubois,France,Growth Monthly,20000,BTC,Deposit,0.022485,Completed,FICTIONAL_DEMO
DEMO052,Camille Laurent,France,Starter Monthly,5000,BTC,Deposit,0.008907,Completed,FICTIONAL_DEMO
DEMO053,Hugo Moreau,France,Elite Monthly,100000,ETH,Swap,0.1342,Completed,FICTIONAL_DEMO
DEMO054,Lea Bernard,France,Growth Monthly,20000,BTC,Deposit,0.008371,Completed,FICTIONAL_DEMO
DEMO055,Louis Petit,France,Growth Monthly,20000,BTC,Deposit,0.001064,Completed,FICTIONAL_DEMO
DEMO056,Marco Rossi,Italy,Growth Monthly,20000,BTC,Withdrawal,0.021796,Completed,FICTIONAL_DEMO
DEMO057,Giulia Romano,Italy,Growth Monthly,20000,BTC,Withdrawal,0.024176,Completed,FICTIONAL_DEMO
DEMO058,Lorenzo Conti,Italy,Elite Monthly,100000,ETH,Swap,0.7765,Completed,FICTIONAL_DEMO
DEMO059,Sofia Ricci,Italy,Growth Monthly,20000,ETH,Withdrawal,0.5842,Completed,FICTIONAL_DEMO
DEMO060,Matteo Gallo,Italy,Premium Monthly,50000,BTC,Swap,0.022498,Failed,FICTIONAL_DEMO
DEMO061,Carlos García,Spain,Starter Monthly,5000,ETH,Withdrawal,0.5511,Completed,FICTIONAL_DEMO
DEMO062,Lucía Martínez,Spain,Growth Monthly,20000,BTC,Withdrawal,0.023027,Completed,FICTIONAL_DEMO
DEMO063,Alejandro López,Spain,Starter Monthly,5000,ETH,Withdrawal,0.3249,Failed,FICTIONAL_DEMO
DEMO064,Carmen Sánchez,Spain,Premium Monthly,50000,ETH,Deposit,0.5435,Completed,FICTIONAL_DEMO
DEMO065,Diego Fernández,Spain,Growth Monthly,20000,ETH,Swap,0.2466,Completed,FICTIONAL_DEMO
DEMO066,Arjun Sharma,India,Growth Monthly,20000,BTC,Swap,0.011678,Failed,FICTIONAL_DEMO
DEMO067,Priya Patel,India,Growth Monthly,20000,ETH,Withdrawal,0.5328,Completed,FICTIONAL_DEMO
DEMO068,Rahul Mehta,India,Premium Monthly,50000,USDT,Deposit,187.47,Completed,FICTIONAL_DEMO
DEMO069,Ananya Iyer,India,Growth Monthly,20000,BTC,Swap,0.022165,Completed,FICTIONAL_DEMO
DEMO070,Vikram Singh,India,Elite Monthly,100000,BTC,Withdrawal,0.017222,Completed,FICTIONAL_DEMO
DEMO071,Wei Chen,China,Starter Monthly,5000,BTC,Deposit,0.017428,Completed,FICTIONAL_DEMO
DEMO072,Li Na,China,Growth Monthly,20000,USDT,Withdrawal,643.12,Completed,FICTIONAL_DEMO
DEMO073,Zhang Min,China,Premium Monthly,50000,BTC,Swap,0.022681,Failed,FICTIONAL_DEMO
DEMO074,Wang Lei,China,Growth Monthly,20000,ETH,Withdrawal,0.5119,Pending,FICTIONAL_DEMO
DEMO075,Liu Fang,China,Elite Monthly,100000,ETH,Deposit,0.1914,Completed,FICTIONAL_DEMO
DEMO076,Hiroshi Tanaka,Japan,Premium Monthly,50000,BTC,Swap,0.005858,Completed,FICTIONAL_DEMO
DEMO077,Yui Sato,Japan,Growth Monthly,20000,USDT,Withdrawal,271.4,Pending,FICTIONAL_DEMO
DEMO078,Haruto Suzuki,Japan,Elite Monthly,100000,BTC,Swap,0.019163,Completed,FICTIONAL_DEMO
DEMO079,Aoi Takahashi,Japan,Starter Monthly,5000,BTC,Withdrawal,0.02384,Pending,FICTIONAL_DEMO
DEMO080,Ren Watanabe,Japan,Growth Monthly,20000,BTC,Deposit,0.000823,Completed,FICTIONAL_DEMO
DEMO081,Min-jun Kim,South Korea,Elite Monthly,100000,ETH,Deposit,0.4296,Pending,FICTIONAL_DEMO
DEMO082,Seo-yeon Park,South Korea,Elite Monthly,100000,ETH,Swap,0.6941,Completed,FICTIONAL_DEMO
DEMO083,Ji-ho Lee,South Korea,Growth Monthly,20000,USDT,Withdrawal,268.61,Pending,FICTIONAL_DEMO
DEMO084,Ha-eun Choi,South Korea,Elite Monthly,100000,BTC,Withdrawal,0.011811,Completed,FICTIONAL_DEMO
DEMO085,Do-yun Kang,South Korea,Starter Monthly,5000,BTC,Deposit,0.016329,Completed,FICTIONAL_DEMO
DEMO086,Ravi Perera,Sri Lanka,Growth Monthly,20000,USDT,Deposit,130.38,Failed,FICTIONAL_DEMO
DEMO087,Anjali Fernando,Sri Lanka,Growth Monthly,20000,BTC,Swap,0.004278,Completed,FICTIONAL_DEMO
DEMO088,Nimal Silva,Sri Lanka,Starter Monthly,5000,USDT,Withdrawal,467.16,Completed,FICTIONAL_DEMO
DEMO089,Kavindi Jayasinghe,Sri Lanka,Elite Monthly,100000,BTC,Swap,0.017296,Completed,FICTIONAL_DEMO
DEMO090,Kasun Wijesinghe,Sri Lanka,Starter Monthly,5000,ETH,Withdrawal,0.4549,Failed,FICTIONAL_DEMO
DEMO091,Maria Santos,Philippines,Starter Monthly,5000,BTC,Swap,0.001817,Pending,FICTIONAL_DEMO
DEMO092,Jose Reyes,Philippines,Starter Monthly,5000,BTC,Withdrawal,0.009118,Completed,FICTIONAL_DEMO
DEMO093,Angela Cruz,Philippines,Elite Monthly,100000,ETH,Deposit,0.5221,Pending,FICTIONAL_DEMO
DEMO094,Miguel Garcia,Philippines,Elite Monthly,100000,BTC,Withdrawal,0.021308,Failed,FICTIONAL_DEMO
DEMO095,Sofia Mendoza,Philippines,Starter Monthly,5000,BTC,Withdrawal,0.014289,Completed,FICTIONAL_DEMO
DEMO096,Muhammad Ali,Pakistan,Premium Monthly,50000,USDT,Withdrawal,153.65,Completed,FICTIONAL_DEMO
DEMO097,Fatima Khan,Pakistan,Premium Monthly,50000,BTC,Swap,0.012964,Completed,FICTIONAL_DEMO
DEMO098,Ahmed Malik,Pakistan,Growth Monthly,20000,ETH,Withdrawal,0.3835,Pending,FICTIONAL_DEMO
DEMO099,Ayesha Hussain,Pakistan,Elite Monthly,100000,BTC,Deposit,0.01017,Completed,FICTIONAL_DEMO
DEMO100,Usman Shah,Pakistan,Premium Monthly,50000,BTC,Swap,0.024916,Failed,FICTIONAL_DEMO"""


def _build_demo_alerts():
    items = []
    for line in _RAW_DEMO_CSV.strip().splitlines():
        user_id, full_name, country, plan, ngn, asset, tx_type, crypto_amount, status, record_type = line.split(',')
        items.append({
            'user_id': user_id,
            'full_name': full_name,
            'country': country,
            'plan': plan,
            'amount_ngn': f'{int(ngn):,}',
            'asset': asset,
            'tx_type': tx_type,
            'crypto_amount': crypto_amount,
            'status': status,
            'record_type': record_type,
        })
    return tuple(items)


DEMO_ALERTS = _build_demo_alerts()
