def check_inputs(held , attended , total , required_percent):

    values = {
        "held": held,
        "attended": attended,
        "total": total,
        "required_percent": required_percent
    }

    for name , value in values.items():

       if not isinstance(value , int):
           raise ValueError(f"{name} must be a whole number, got {value!r}")

    if held < 0 or attended < 0:
        raise ValueError("held and attended cannot be negative")
    if total < 1:
        raise ValueError("total must be at least 1")
    if not 1 <= required_percent <= 100:
        raise ValueError("required_percent must be between 1 and 100")
    if attended > held:
        raise ValueError(f"attended ({attended}) cannot exceed held ({held})")
    if held > total:
        raise ValueError(f"held ({held}) cannot exceed total ({total})")




def needed_total(total , required_percent):
    # Floor division rounds down, so negating before and after turns it into ceiling
    # Avoids floats, so exact boundary cases (like exactly 75%) stay correct
    return -(-(required_percent * total) // 100)


def get_verdict(held , attended , total , required_percent):
    check_inputs(held , attended , total , required_percent)

    #classes to attend
    needed = needed_total(total , required_percent)
    #classes left 
    remaining = total - held
    #classes to attend to complete required percentage
    must_attend_more = max(0 , needed - attended)

    raw_can_skip = remaining - must_attend_more

    current_percentage = round(attended * 100 / held, 2) if held > 0 else None
    best_case_percentage = round((attended + remaining) * 100 / total, 2)

    if raw_can_skip < 0:
        verdict = "impossible"
    elif remaining == 0:
        verdict = "safe"          
    elif raw_can_skip == 0:
        verdict = "tight"         
    else:
        verdict = "safe"

    return {
        "verdict": verdict,
        "current_percentage": current_percentage,
        "best_case_percentage": best_case_percentage,
        "classes_needed_total": needed,
        "classes_remaining": remaining,
        "must_attend_more": must_attend_more,
        "can_skip": max(0, raw_can_skip),
    }