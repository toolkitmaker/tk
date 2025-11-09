#!/usr/bin/env python3
"""
EDU EMAIL GENERATOR - Student Verification Bypass Tool
Generates realistic .edu email addresses for testing student verification systems
"""

import random
import string
from typing import List, Optional
from pathlib import Path

# Real .edu domains from various universities
EDU_DOMAINS = [
    "student.umich.edu",
    "mail.umich.edu",
    "email.arizona.edu",
    "email.ucsb.edu",
    "mail.ucr.edu",
    "email.ucdavis.edu",
    "mail.berkeley.edu",
    "email.stanford.edu",
    "mail.stanford.edu",
    "student.ucla.edu",
    "mail.ucla.edu",
    "email.usc.edu",
    "mail.usc.edu",
    "student.utexas.edu",
    "mail.utexas.edu",
    "email.utexas.edu",
    "student.psu.edu",
    "mail.psu.edu",
    "email.psu.edu",
    "student.osu.edu",
    "mail.osu.edu",
    "email.osu.edu",
    "student.ucf.edu",
    "mail.ucf.edu",
    "email.ucf.edu",
    "student.fsu.edu",
    "mail.fsu.edu",
    "email.fsu.edu",
    "student.ufl.edu",
    "mail.ufl.edu",
    "email.ufl.edu",
    "student.uga.edu",
    "mail.uga.edu",
    "email.uga.edu",
    "student.gatech.edu",
    "mail.gatech.edu",
    "email.gatech.edu",
    "student.unc.edu",
    "mail.unc.edu",
    "email.unc.edu",
    "student.ncsu.edu",
    "mail.ncsu.edu",
    "email.ncsu.edu",
    "student.duke.edu",
    "mail.duke.edu",
    "email.duke.edu",
    "student.vt.edu",
    "mail.vt.edu",
    "email.vt.edu",
    "student.umd.edu",
    "mail.umd.edu",
    "email.umd.edu",
    "student.rutgers.edu",
    "mail.rutgers.edu",
    "email.rutgers.edu",
    "student.tamu.edu",
    "mail.tamu.edu",
    "email.tamu.edu",
    "student.utexas.edu",
    "mail.utexas.edu",
    "email.utexas.edu",
    "student.uiuc.edu",
    "mail.uiuc.edu",
    "email.uiuc.edu",
    "student.purdue.edu",
    "mail.purdue.edu",
    "email.purdue.edu",
    "student.indiana.edu",
    "mail.indiana.edu",
    "email.indiana.edu",
    "student.wisc.edu",
    "mail.wisc.edu",
    "email.wisc.edu",
    "student.umn.edu",
    "mail.umn.edu",
    "email.umn.edu",
    "student.iastate.edu",
    "mail.iastate.edu",
    "email.iastate.edu",
    "student.missouri.edu",
    "mail.missouri.edu",
    "email.missouri.edu",
    "student.ku.edu",
    "mail.ku.edu",
    "email.ku.edu",
    "student.ou.edu",
    "mail.ou.edu",
    "email.ou.edu",
    "student.okstate.edu",
    "mail.okstate.edu",
    "email.okstate.edu",
    "student.ttu.edu",
    "mail.ttu.edu",
    "email.ttu.edu",
    "student.baylor.edu",
    "mail.baylor.edu",
    "email.baylor.edu",
    "student.tcu.edu",
    "mail.tcu.edu",
    "email.tcu.edu",
    "student.smu.edu",
    "mail.smu.edu",
    "email.smu.edu",
    "student.byu.edu",
    "mail.byu.edu",
    "email.byu.edu",
    "student.colorado.edu",
    "mail.colorado.edu",
    "email.colorado.edu",
    "student.csu.edu",
    "mail.csu.edu",
    "email.csu.edu",
    "student.asu.edu",
    "mail.asu.edu",
    "email.asu.edu",
    "student.nau.edu",
    "mail.nau.edu",
    "email.nau.edu",
    "student.unlv.edu",
    "mail.unlv.edu",
    "email.unlv.edu",
    "student.unr.edu",
    "mail.unr.edu",
    "email.unr.edu",
    "student.oregonstate.edu",
    "mail.oregonstate.edu",
    "email.oregonstate.edu",
    "student.uoregon.edu",
    "mail.uoregon.edu",
    "email.uoregon.edu",
    "student.washington.edu",
    "mail.washington.edu",
    "email.washington.edu",
    "student.wsu.edu",
    "mail.wsu.edu",
    "email.wsu.edu",
    "student.boisestate.edu",
    "mail.boisestate.edu",
    "email.boisestate.edu",
    "student.idaho.edu",
    "mail.idaho.edu",
    "email.idaho.edu",
    "student.montana.edu",
    "mail.montana.edu",
    "email.montana.edu",
    "student.wyoming.edu",
    "mail.wyoming.edu",
    "email.wyoming.edu",
    "student.ndsu.edu",
    "mail.ndsu.edu",
    "email.ndsu.edu",
    "student.sdsu.edu",
    "mail.sdsu.edu",
    "email.sdsu.edu",
    "student.csun.edu",
    "mail.csun.edu",
    "email.csun.edu",
    "student.csulb.edu",
    "mail.csulb.edu",
    "email.csulb.edu",
    "student.calpoly.edu",
    "mail.calpoly.edu",
    "email.calpoly.edu",
    "student.sjsu.edu",
    "mail.sjsu.edu",
    "email.sjsu.edu",
    "student.sfsu.edu",
    "mail.sfsu.edu",
    "email.sfsu.edu",
    "student.csueastbay.edu",
    "mail.csueastbay.edu",
    "email.csueastbay.edu",
    "student.csusm.edu",
    "mail.csusm.edu",
    "email.csusm.edu",
    "student.fullerton.edu",
    "mail.fullerton.edu",
    "email.fullerton.edu",
    "student.csudh.edu",
    "mail.csudh.edu",
    "email.csudh.edu",
    "student.csufresno.edu",
    "mail.csufresno.edu",
    "email.csufresno.edu",
    "student.csusacramento.edu",
    "mail.csusacramento.edu",
    "email.csusacramento.edu",
    "student.csustan.edu",
    "mail.csustan.edu",
    "email.csustan.edu",
    "student.csusb.edu",
    "mail.csusb.edu",
    "email.csusb.edu",
    "student.csudominguez.edu",
    "mail.csudominguez.edu",
    "email.csudominguez.edu",
    "student.csulb.edu",
    "mail.csulb.edu",
    "email.csulb.edu",
    "student.csun.edu",
    "mail.csun.edu",
    "email.csun.edu",
    "student.csus.edu",
    "mail.csus.edu",
    "email.csus.edu",
    "student.csufresno.edu",
    "mail.csufresno.edu",
    "email.csufresno.edu",
    "student.csusacramento.edu",
    "mail.csusacramento.edu",
    "email.csusacramento.edu",
    "student.csustan.edu",
    "mail.csustan.edu",
    "email.csustan.edu",
    "student.csusb.edu",
    "mail.csusb.edu",
    "email.csusb.edu",
    "student.csudominguez.edu",
    "mail.csudominguez.edu",
    "email.csudominguez.edu",
    "student.csulb.edu",
    "mail.csulb.edu",
    "email.csulb.edu",
    "student.csun.edu",
    "mail.csun.edu",
    "email.csun.edu",
    "student.csus.edu",
    "mail.csus.edu",
    "email.csus.edu",
    "student.csufresno.edu",
    "mail.csufresno.edu",
    "email.csufresno.edu",
    "student.csusacramento.edu",
    "mail.csusacramento.edu",
    "email.csusacramento.edu",
    "student.csustan.edu",
    "mail.csustan.edu",
    "email.csustan.edu",
    "student.csusb.edu",
    "mail.csusb.edu",
    "email.csusb.edu",
    "student.csudominguez.edu",
    "mail.csudominguez.edu",
    "email.csudominguez.edu",
    "student.csulb.edu",
    "mail.csulb.edu",
    "email.csulb.edu",
    "student.csun.edu",
    "mail.csun.edu",
    "email.csun.edu",
    "student.csus.edu",
    "mail.csus.edu",
    "email.csus.edu",
    "student.csufresno.edu",
    "mail.csufresno.edu",
    "email.csufresno.edu",
    "student.csusacramento.edu",
    "mail.csusacramento.edu",
    "email.csusacramento.edu",
    "student.csustan.edu",
    "mail.csustan.edu",
    "email.csustan.edu",
    "student.csusb.edu",
    "mail.csusb.edu",
    "email.csusb.edu",
    "student.csudominguez.edu",
    "mail.csudominguez.edu",
    "email.csudominguez.edu",
]

# Common first names for realistic generation
FIRST_NAMES = [
    "james", "john", "robert", "michael", "william", "david", "richard", "joseph",
    "thomas", "charles", "christopher", "daniel", "matthew", "anthony", "mark",
    "donald", "steven", "paul", "andrew", "joshua", "kenneth", "kevin", "brian",
    "george", "timothy", "ronald", "jason", "edward", "jeffrey", "ryan",
    "jacob", "gary", "nicholas", "eric", "jonathan", "stephen", "larry", "justin",
    "scott", "brandon", "benjamin", "samuel", "frank", "gregory", "raymond",
    "alexander", "patrick", "jack", "dennis", "jerry", "tyler", "aaron", "jose",
    "henry", "adam", "douglas", "nathan", "zachary", "kyle", "noah", "ethan",
    "jeremy", "walter", "christian", "keith", "roger", "terry", "austin", "sean",
    "gerald", "carl", "harold", "lawrence", "joe", "juan", "arthur", "albert",
    "willie", "alan", "wayne", "roy", "ralph", "randy", "eugene", "vincent",
    "louis", "philip", "bobby", "johnny", "russell", "howard", "victor", "billy",
    "mary", "patricia", "jennifer", "linda", "elizabeth", "barbara", "susan",
    "jessica", "sarah", "karen", "nancy", "lisa", "betty", "margaret", "sandra",
    "ashley", "kimberly", "emily", "donna", "michelle", "dorothy", "carol",
    "amanda", "melissa", "deborah", "stephanie", "rebecca", "sharon", "laura",
    "cynthia", "kathleen", "amy", "shirley", "angela", "helen", "anna", "brenda",
    "pamela", "nicole", "samantha", "katherine", "emma", "christine", "debra",
    "rachel", "carolyn", "janet", "virginia", "maria", "heather", "diane",
    "julie", "joyce", "victoria", "kelly", "christina", "joan", "evelyn",
    "judith", "megan", "cheryl", "andrea", "hannah", "jacqueline", "martha",
    "gloria", "teresa", "sara", "janice", "marie", "julia", "grace", "judy",
    "theresa", "madison", "beverly", "denise", "marilyn", "amber", "danielle",
    "rose", "brittany", "diana", "abigail", "jane", "lori", "alexis", "marie",
]

# Common last names
LAST_NAMES = [
    "smith", "johnson", "williams", "brown", "jones", "garcia", "miller", "davis",
    "rodriguez", "martinez", "hernandez", "lopez", "wilson", "anderson", "thomas",
    "taylor", "moore", "jackson", "martin", "lee", "thompson", "white", "harris",
    "sanchez", "clark", "ramirez", "lewis", "robinson", "walker", "young",
    "allen", "king", "wright", "scott", "torres", "nguyen", "hill", "flores",
    "green", "adams", "nelson", "baker", "hall", "rivera", "campbell", "mitchell",
    "carter", "roberts", "gomez", "phillips", "evans", "turner", "diaz", "parker",
    "cruz", "edwards", "collins", "reyes", "stewart", "morris", "morales", "murphy",
    "cook", "rogers", "gutierrez", "ortiz", "morgan", "cooper", "peterson", "bailey",
    "reed", "kelly", "howard", "ramos", "kim", "cox", "ward", "richardson",
    "watson", "brooks", "chavez", "wood", "james", "bennett", "gray", "mendoza",
    "ruiz", "hughes", "price", "alvarez", "castillo", "sanders", "patel", "myers",
    "long", "ross", "foster", "jimenez", "powell", "jenkins", "perry", "russell",
    "sullivan", "bell", "coleman", "butler", "henderson", "barnes", "gonzales",
    "fisher", "vasquez", "simmons", "romero", "jordan", "patterson", "alexander",
    "hamilton", "graham", "reynolds", "griffin", "wallace", "moreno", "west",
    "cole", "hayes", "bryant", "herrera", "gibson", "ellis", "tran", "medina",
    "aguilar", "stevens", "murray", "ford", "castro", "marshall", "owens",
    "harrison", "fernandez", "mcdonald", "woods", "washington", "kennedy",
    "wells", "vargas", "henry", "chen", "freeman", "webb", "tucker", "guzman",
    "burns", "crawford", "olson", "simpson", "porter", "hunter", "gordon",
    "mendez", "silva", "shaw", "snyder", "mason", "dixon", "munoz", "hunt",
    "hicks", "holmes", "palmer", "wagner", "black", "robertson", "boyd",
    "rose", "stone", "salazar", "fox", "warren", "mills", "meyer", "rice",
    "schmidt", "garza", "daniels", "ferguson", "nichols", "stephens", "soto",
    "weaver", "ryan", "gardner", "payne", "grant", "dunn", "kelley", "spencer",
    "hawkins", "arnold", "pierce", "vazquez", "hansen", "peters", "santos",
    "hart", "bradley", "knight", "elliott", "cunningham", "duncan", "armstrong",
    "hudson", "carroll", "lane", "riley", "andrews", "alvarado", "ray", "delgado",
    "berry", "perkins", "hoffman", "johnston", "matthews", "peña", "richards",
    "contreras", "willis", "carpenter", "lawrence", "sandoval", "guerrero",
    "george", "chapman", "rios", "estrada", "ortega", "watkins", "greene",
    "nunez", "wheeler", "valdez", "harper", "burke", "larson", "santiago",
    "maldonado", "morrison", "franklin", "carlson", "austin", "dominguez",
    "carr", "lawson", "jacobs", "obrien", "lynch", "singh", "vega", "bishop",
    "montgomery", "oliver", "jensen", "harvey", "williamson", "gilbert", "dean",
    "simmons", "larson", "foster", "fuller", "mccarthy", "lucas", "fields",
    "parks", "yang", "little", "banks", "padilla", "day", "walsh", "bowman",
    "schultz", "luna", "fowler", "mejia", "davidson", "acosta", "brewer",
    "may", "holland", "juarez", "newman", "pearson", "curtis", "cortez",
    "douglas", "schneider", "joseph", "barrett", "navarro", "figueroa", "keller",
    "avila", "wade", "molina", "stanley", "hopkins", "campos", "barnett",
    "bates", "chambers", "caldwell", "boone", "norman", "harrington", "casey",
    "patton", "logan", "bowers", "mueller", "glover", "floyd", "hartman",
    "buchanan", "cobb", "french", "kramer", "mccormick", "clarke", "tyler",
    "gibbs", "moody", "conner", "sparks", "mcguire", "leon", "bauer", "norton",
    "pope", "flynn", "hogan", "robles", "salinas", "yates", "lindsey", "lloyd",
    "marsh", "mcbride", "owen", "solomon", "antunez", "mckenzie", "serrano",
    "mead", "vang", "stafford", "gallegos", "hodge", "villegas", "duke",
    "odom", "pace", "sosa", "barry", "carrillo", "morton", "richards", "crosby",
    "ayala", "case", "dickson", "acevedo", "underwood", "bond", "arroyo",
    "juarez", "vaughn", "herring", "hess", "anthony", "mora", "valentine",
    "mcconnell", "galvan", "gay", "buchanan", "santana", "zimmerman", "silva",
    "franklin", "mccarthy", "hodges", "novak", "glenn", "barnes", "finley",
    "cantu", "wise", "gates", "chandler", "bryant", "barron", "solis", "saunders",
    "marsh", "morrow", "calhoun", "colon", "delacruz", "baird", "sanford",
    "potter", "lowe", "fowler", "henson", "mccullough", "hays", "duran",
    "valle", "fry", "rivas", "mccarty", "schwartz", "stuart", "benson", "fitzgerald",
    "briggs", "mahoney", "weiss", "hoover", "wilkins", "nicholson", "underwood",
    "farley", "bauer", "mccormick", "harmon", "guerra", "mcdowell", "carey",
    "stafford", "gallegos", "hodge", "villegas", "duke", "odom", "pace", "sosa",
    "barry", "carrillo", "morton", "richards", "crosby", "ayala", "case", "dickson",
    "acevedo", "underwood", "bond", "arroyo", "juarez", "vaughn", "herring",
    "hess", "anthony", "mora", "valentine", "mcconnell", "galvan", "gay",
    "buchanan", "santana", "zimmerman", "silva", "franklin", "mccarthy", "hodges",
    "novak", "glenn", "barnes", "finley", "cantu", "wise", "gates", "chandler",
    "bryant", "barron", "solis", "saunders", "marsh", "morrow", "calhoun", "colon",
    "delacruz", "baird", "sanford", "potter", "lowe", "fowler", "henson",
    "mccullough", "hays", "duran", "valle", "fry", "rivas", "mccarty", "schwartz",
    "stuart", "benson", "fitzgerald", "briggs", "mahoney", "weiss", "hoover",
    "wilkins", "nicholson", "underwood", "farley", "bauer", "mccormick", "harmon",
    "guerra", "mcdowell", "carey", "stafford", "gallegos", "hodge", "villegas",
    "duke", "odom", "pace", "sosa", "barry", "carrillo", "morton", "richards",
    "crosby", "ayala", "case", "dickson", "acevedo", "underwood", "bond", "arroyo",
    "juarez", "vaughn", "herring", "hess", "anthony", "mora", "valentine",
    "mcconnell", "galvan", "gay", "buchanan", "santana", "zimmerman", "silva",
    "franklin", "mccarthy", "hodges", "novak", "glenn", "barnes", "finley",
    "cantu", "wise", "gates", "chandler", "bryant", "barron", "solis", "saunders",
    "marsh", "morrow", "calhoun", "colon", "delacruz", "baird", "sanford",
    "potter", "lowe", "fowler", "henson", "mccullough", "hays", "duran", "valle",
    "fry", "rivas", "mccarty", "schwartz", "stuart", "benson", "fitzgerald",
    "briggs", "mahoney", "weiss", "hoover", "wilkins", "nicholson", "underwood",
    "farley", "bauer", "mccormick", "harmon", "guerra", "mcdowell", "carey",
]


class EduEmailGenerator:
    """Generate realistic .edu email addresses for testing"""
    
    def __init__(self):
        self.domains = EDU_DOMAINS
        self.first_names = FIRST_NAMES
        self.last_names = LAST_NAMES
    
    def generate_username(self, pattern: str = "random") -> str:
        """
        Generate username based on pattern
        
        Patterns:
        - random: Random first.last format
        - firstlast: firstname.lastname
        - firstlastnum: firstname.lastname## (with numbers)
        - firstinitiallast: f.lastname
        - firstlastinitial: firstname.l
        - firstinitiallastnum: f.lastname##
        - studentid: student####
        - netid: random alphanumeric
        """
        if pattern == "random":
            pattern = random.choice([
                "firstlast", "firstlastnum", "firstinitiallast", 
                "firstlastinitial", "firstinitiallastnum", "studentid", "netid"
            ])
        
        first = random.choice(self.first_names)
        last = random.choice(self.last_names)
        
        if pattern == "firstlast":
            return f"{first}.{last}"
        elif pattern == "firstlastnum":
            num = random.randint(10, 9999)
            return f"{first}.{last}{num}"
        elif pattern == "firstinitiallast":
            return f"{first[0]}.{last}"
        elif pattern == "firstlastinitial":
            return f"{first}.{last[0]}"
        elif pattern == "firstinitiallastnum":
            num = random.randint(10, 9999)
            return f"{first[0]}.{last}{num}"
        elif pattern == "studentid":
            num = random.randint(100000, 9999999)
            return f"student{num}"
        elif pattern == "netid":
            length = random.randint(6, 10)
            chars = string.ascii_lowercase + string.digits
            return ''.join(random.choice(chars) for _ in range(length))
        else:
            return f"{first}.{last}"
    
    def generate_email(self, domain: Optional[str] = None, pattern: str = "random") -> str:
        """Generate a complete .edu email address"""
        if domain is None:
            domain = random.choice(self.domains)
        
        username = self.generate_username(pattern)
        return f"{username}@{domain}"
    
    def generate_batch(self, count: int = 10, domain: Optional[str] = None, pattern: str = "random") -> List[str]:
        """Generate multiple .edu email addresses"""
        emails = []
        for _ in range(count):
            emails.append(self.generate_email(domain, pattern))
        return emails
    
    def validate_format(self, email: str) -> bool:
        """Validate that email has .edu domain"""
        return email.endswith('.edu') and '@' in email
    
    def get_domains(self) -> List[str]:
        """Get list of available .edu domains"""
        return self.domains.copy()


def main():
    """CLI interface"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="Generate realistic .edu email addresses for student verification bypass"
    )
    parser.add_argument(
        "-n", "--count", type=int, default=1,
        help="Number of emails to generate (default: 1)"
    )
    parser.add_argument(
        "-d", "--domain", type=str, default=None,
        help="Specific .edu domain to use (default: random)"
    )
    parser.add_argument(
        "-p", "--pattern", type=str, default="random",
        choices=["random", "firstlast", "firstlastnum", "firstinitiallast", 
                 "firstlastinitial", "firstinitiallastnum", "studentid", "netid"],
        help="Username pattern (default: random)"
    )
    parser.add_argument(
        "-o", "--output", type=str, default=None,
        help="Output file to save emails (default: stdout)"
    )
    parser.add_argument(
        "--list-domains", action="store_true",
        help="List all available .edu domains"
    )
    
    args = parser.parse_args()
    
    generator = EduEmailGenerator()
    
    if args.list_domains:
        print("Available .edu domains:")
        for domain in generator.get_domains():
            print(f"  {domain}")
        return
    
    emails = generator.generate_batch(args.count, args.domain, args.pattern)
    
    if args.output:
        with open(args.output, 'w') as f:
            for email in emails:
                f.write(f"{email}\n")
        print(f"[+] Generated {len(emails)} emails and saved to {args.output}")
    else:
        for email in emails:
            print(email)


if __name__ == "__main__":
    main()

