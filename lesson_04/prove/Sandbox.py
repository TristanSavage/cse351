CITIES = (
    'sandiego',
    'philadelphia',
    'san_antonio',
    'san_jose',
    'new_york',
    'houston',
    'dallas',
    'chicago',
    'los_angeles',
    'phoenix',
)

# print(CITIES)
print()

item = 'city',3,'temp'

city_dict = {city: list() for city in CITIES}
print(city_dict)
city_dict['sandiego'].append(item)
city_dict['sandiego'].append(item)
city_dict['sandiego'].append(item)
print(city_dict)

# total = 0
# for item in city_dict['sandiego']:
#     total += item[1]
#     print(item[1])

# print(total)

print((item[1] for item in city_dict['sandiego']))


print()