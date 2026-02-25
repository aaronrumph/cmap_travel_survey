"""This module is meant to emulate the function of R/recoding.R from CMAP's repo"""

# mode translation dicts
mode_detailed_mdt = {
    "101": "walk",
    "102": "personal bike",
    "103": "bike share",
    "104": "bike share",
    "201": "motorcycle",
    "202": "personal auto (driver)",
    "203": "personal auto (passenger)",
    "301": "carpool",
    "401": "school bus",
    "500": "rail and bus",
    "501": "bus",
    "502": "paratransit",
    "503": "paratransit",
    "504": "paratransit",
    "505": "train",
    "506": "local transit",
    "509": "transit",
    "601": "private shuttle",
    "701": "taxi",
    "702": "private limo",
    "703": "private car",
    "704": "rideshare",
    "705": "shared rideshare",
    "801": "airplane",
    "997": "other",
    "-9": "missing",
    "-1": "beginning",
}

mode_detailed_tt = {
    "1": "walk",
    "2": "bike",
    "3": "personal auto (driver)",
    "4": "personal auto (passenger)",
    "5": "CTA bus",
    "6": "CTA train",
    "7": "Pace",
    "8": "Metra",
    "9": "private shuttle",
    "10": "paratransit",
    "11": "school bus",
    "12": "taxi",
    "15": "transit (many)",
    "97": "other",
}


# trip purpose translation dicts
tpurp_detailed_mdt = {
    "1": "Typical home activities",
    "2": "Worked at home (paid)",
    "3": "Worked at fixed work location",
    "4": "Worked at non-fixed work location",
    "5": "Work related (off-site meeting)",
    "6": "Attended school or daycare / studied",
    "7": "Volunteered",
    "8": "Shopped (non-routine like for appliances, cars, home furnishings)",
    "9": "Shopped (routine like grocery, clothing)",
    "10": "Drive-thru errands (ATM, dry cleaning, pharmacy, etc.)",
    "11": "Serviced a vehicle (purchased gas, regular maintenance)",
    "12": "Health care visit for self",
    "13": "Health care visit for someone else",
    "14": "Visited a person staying at the hospital",
    "15": "Non-shopping errands (banking, post office, government, etc.)",
    "16": "Drive thru / take-out dining",
    "17": "Ate / dined out",
    "18": "Socialized with friends",
    "19": "Socialized with relatives",
    "20": "Attended a community event",
    "21": "Attended a religious event",
    "22": "Exercised outdoors",
    "23": "Went to the gym",
    "24": "Other recreation",
    "25": "Attended a major special event",
    "26": "Drop off / Pick up passenger(s) / child(ren)",
    "27": "Accompanied someone else",
    "28": "Changed travel mode / transferred",
    "97": "Something else",
    "-7": "Missing",
    "-8": "Missing",
    "-9": "Missing",
}

tpurp_detailed_tt = {
    "1": "Working at home (for pay)",
    "2": "All other home activities",
    "3": "Work/Job",
    "4": "All other activities at work",
    "5": "Attending class",
    "6": "All other activities at school",
    "7": "Change type of transportation/transfer",
    "8": "Dropped off passenger from car",
    "9": "Picked up passenger",
    "10": "Other - transportation",
    "11": "Work/Business related",
    "12": "Service private vehicle",
    "13": "Routine shopping",
    "14": "Shopping for major purpose",
    "15": "Household errands",
    "16": "Personal business",
    "17": "Eat meal outside of home",
    "18": "Health care",
    "19": "Civic/religious activities",
    "20": "Recreation/entertainment",
    "21": "Visit friends/relatives",
    "24": "Loop trip",
    # ,"97" : "Other"
}


# income translation dicts
income_detailed_tt = {
    "1": "less than $20,000",
    "2": "$20,000 to $34,999",
    "3": "$35,000 to $49,999",
    "4": "$50,000 to $59,999",
    "5": "$60,000 to $74,999",
    "6": "$75,000 to $99,999",
    "7": "$100,000 or more",
    "9": "refused",
}

income_detailed_mdt = {
    "1": "less than $15,000",
    "2": "$15,000 to $24,999",
    "3": "$25,000 to $29,999",
    "4": "$30,000 to $34,999",
    "5": "$35,000 to $49,999",
    "6": "$50,000 to $59,999",
    "7": "$60,000 to $74,999",
    "8": "$75,000 to $99,999",
    "9": "$100,000 to $149,999",
    "10": "$150,000 or more",
    "-9": "not ascertained",
    "-8": "don't know",
    "-7": "prefer not to answer",
}


# income buckets dicts
income_buckets_mdt = {
    "low": [
        "less than $15,000",
        "$15,000 to $ 24,999",
        "25,000 to $29,999",
        "$30,000 to $34,999",
    ],
    "middle-low": ["$35,000 to $49,999", "$50,000 to $59,999"],
    "middle-high": ["$60,000 to $74,999", "$75,000 to $99,999"],
    "high": ["$100,000 to $149,999", "$150,000 or more"],
    "missing": ["not ascertained", "don't know", "prefer not to answer"],
}

income_buckets_tt = {
    "low": ["less than $20,000", "$20,000 to $34,999"],
    "middle-low": ["$35,000 to $49,999", "$50,000 to $59,999"],
    "middle-high": ["$60,000 to $74,999", "$75,000 to $99,999"],
    "high": ["$100,000 or more"],
    "missing": ["refused"],
}


# county codes
cmap_seven_counties = {31, 43, 89, 93, 97, 111, 197}
map_nine_counties = cmap_seven_counties.union({37, 63})
# second set of sets is "17" + county code (with leading zero)
cmap_state_seven_counties = {
    "17" + str(county_code).zfill(3) for county_code in cmap_seven_counties
}
