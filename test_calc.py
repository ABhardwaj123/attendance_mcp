from calc import needed_total , get_verdict


assert needed_total(41 , 75) == 31
assert needed_total(40 , 75) == 30
assert get_verdict(20, 15, 41, 75)["can_skip"] == 5
assert get_verdict(20, 10, 40, 75)["verdict"] == "tight"
assert get_verdict(20, 5, 40, 75)["verdict"] == "impossible"
assert get_verdict(40, 30, 40, 75)["verdict"] == "safe"
assert get_verdict(40, 29, 40, 75)["verdict"] == "impossible"
assert get_verdict(0, 0, 40, 75)["current_percentage"] is None
print("all passed")