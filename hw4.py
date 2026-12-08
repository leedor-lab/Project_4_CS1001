import hw3
import build_data
import sys
from data import CountyDemographics
supported_fields=["Education.Bachelor's Degree or Higher",
"Education.High School or Higher",
"Ethnicities.American Indian and Alaska Native Alone",
"Ethnicities.Asian Alone",
"Ethnicities.Black Alone",
"Ethnicities.Hispanic or Latino",
"Ethnicities.Native Hawaiian and Other Pacific Islander Alone",
"Ethnicities.Two or More Races",
"Ethnicities.White Alone",
"Ethnicities.White Alone, not Hispanic or Latino",
"Income.Persons Below Poverty Level"]
#the purpose is to split the given field into two strings to be used for processing
#the input is a string and the output is a list of two strings
def read_parse(line: str)->list[str]:
    no_white_space=line.strip()
    if no_white_space not in supported_fields:
        raise ValueError("This is an Unsupported Field")
    parts=no_white_space.split(".",1)
    return parts
#the purpsoe is to check the operation and filter each one into pieces
#the input is a string and the output is a list 
def line_parse(line: str)->list:
   parts=[word.strip() for word in line.split(":")]
   operation=parts[0]
   if operation=="population-total" or operation=="display":
       if len(parts)!=1:
          raise ValueError(f"{operation} doesn't accept any arguments")
       return [operation]
   elif operation=="filter-state":
       if len(parts)!=2:
           raise ValueError(f"{operation} only accepts 1 argument")
       if parts[1]=="":
           raise ValueError("There is no state abrev. entered")
       return [operation,parts[1]]
   elif operation=="population" or operation=="percent":
        if len(parts)!=2:
            raise ValueError(f"{operation} accepts only one argument")
        read_parse(parts[1])
        return[operation, parts[1]]
   elif operation=="filter-lt" or operation=="filter-gt":
       if len(parts)!=3:
           raise ValueError(f"{operation} requires a field and number")
       read_parse(parts[1])
       num=float(parts[2])
       return[operation, parts[1],num]
   else:
       raise ValueError(f"{operation} is an unknown operation")
#the purpsoe is to read the filename and return all the contents of it
# input is a filename as a str and output is a list of strings in the file
def read_lines(filename:str)->list[str]:
    with open(filename, "r") as f:
              return f.readlines()
#the purpose is to return counties that have a field value greater than the threshold
#the inputs are counties, field as a string, and threshold as a float, the output is a list of counties.
def filter_gt(counties: list[CountyDemographics], field: str, threshold: float)->list[CountyDemographics]:
    category,key=read_parse(field)
    if category=="Education":
        return hw3.education_greater_than(counties, key, threshold)
    elif category=="Ethnicities":
        return hw3.ethnicity_greater_than(counties, key, threshold)
    else:
        return hw3.below_poverty_level_greater_than(counties,threshold)
        
#the purpose is to return counties that have a field value less than the threshold
#the inputs are counties, field as a string, and threshold as a float, the output is a list of counties.
def filter_lt(counties: list[CountyDemographics], field: str, threshold: float)->list[CountyDemographics]:
    category,key=read_parse(field)
    if category=="Education":
        return hw3.education_less_than(counties, key, threshold)
    elif category=="Ethnicities":
        return hw3.ethnicity_less_than(counties, key, threshold)
    else:
        return hw3.below_poverty_level_less_than(counties,threshold)
#the purpose is to calculate how many people in the county match the given field
#the input is. a lis tof counties and the output is a float
def field_pop(counties:list[CountyDemographics], field: str)-> float:
    category,key=read_parse(field)
    if category== "Education":
        return hw3.population_by_education(counties, key)
    elif category== "Ethnicities":
        return hw3.population_by_ethnicity(counties,key)
    else:
        return hw3.population_below_poverty_level(counties)
#the purpose of this function is to calculate  weighted population percent of people matching the field
#the inpiuts are list of counties, field as a str and the output is a float
def field_per(counties:list[CountyDemographics], field: str)-> float:
    if hw3.population_total(counties)==0:
        raise ValueError("no percentage, population is zero")
    category,key=read_parse(field)
    if category== "Education":
        return hw3.percent_by_education(counties, key)
    elif category== "Ethnicities":
        return hw3.percent_by_ethnicity(counties,key)
    else:
        return hw3.percent_below_poverty_level(counties)
#purpose is to create a description of eahc county
#the input is a county and the output is a string
def describe_county(county: CountyDemographics)->str:
    lines=[f"{county.county}, {county.state}"]
    lines.append(f"  2014 Population: {county.population['2014 Population']}")
    for key, value in county.education.items():
        lines.append(f"Education.{key}: {value}")
    for key, value in county.ethnicities.items():
        lines.append(f"Ethnicities.{key}: {value}")
    lines.append(f"Income.Persons Below Poverty Level: {county.income['Persons Below Poverty Level']}")
    return "\n".join(lines)
#the purpose of this function is to do an operation parse and then print it then return the new list
#the input is the counties and the output is the new list
def compute_operation(counties: list[CountyDemographics],op:list)-> list[CountyDemographics]:
    operation=op[0]
    if operation=="population-total":
        print(f"2014 population: {hw3.population_total(counties)}")
        return counties
    elif operation=="filter-state":
        new_counties=hw3.filter_by_state(counties, op[1])
        print(f"Filter: state == {op[1]} ({len(new_counties)} entries)")
        return new_counties
    elif operation=="population":
        pop=field_pop(counties, op[1])
        print(f"2014 {op[1]} population: {pop}")
        return counties
    elif operation=="percent":
        per=field_per(counties, op[1])
        print(f"2014 {op[1]} percentage: {per}")
        return counties
    elif operation=="filter-gt":
        new_counties=filter_gt(counties, op[1], op[2])
        print(f"Filter: {op[1]} gt {op[2]} ({len(new_counties)} entries)")
        return new_counties
    elif operation=="filter-lt":
        new_counties=filter_lt(counties, op[1], op[2])
        print(f"Filter: {op[1]} lt {op[2]} ({len(new_counties)} entries)")
        return new_counties
    elif operation=="display":
        for county in counties:
            print(describe_county(county))
            print()
        return counties
#The prupose of this function is to run each operation in order and identify each error at each line num
# the input is the file's lines and the output is a print statement of the outcome
def check_errors(lines: list[str], counties: list[CountyDemographics])->None:
    current=counties
    for num, line in enumerate(lines, start=1):
        if line.strip()=="":
            continue
        try:
            op=line_parse(line)
            current=compute_operation(current, op)
        except ValueError as e:
            print(f"Error on line {num}: {e}")
# the purpsoe is to Load the dataset then print the initial number of entries, then process each operation in order.
#the input is the file and the output is a print statement
def main()->None:
    if len(sys.argv)!=2:
        print("Usage: python3 hw4.py <operations file>")
        sys.exit(1)
    try:
        lines=read_lines(sys.argv[1])
    except OSError as e:
        print(f"Error: could not open {sys.argv[1]}: {e}")
        sys.exit(1)
    counties=build_data.get_data()
    print(f"Loaded {len(counties)} entries")
    check_errors(lines, counties)
if __name__=="__main__":
    main()