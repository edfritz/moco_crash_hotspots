# Data notes (static snapshot)

Rows in file: 127763

## All columns (converted to snake_case)

report_number, local_case_number, agency_name, acrs_report_type, crash_date_time, hit_run, route_type, lane_direction, lane_type, number_of_lanes, direction, distance, distance_unit, road_grade, road_name, cross_street_name, off_road_description, municipality, related_non_motorist, at_fault, collision_type, weather, surface_condition, light, traffic_control, driver_substance_abuse, non_motorist_substance_abuse, first_harmful_event, second_harmful_event, junction, intersection_type, road_alignment, road_condition, road_division, latitude, longitude, location

## Expected columns that are MISSING: none

## Values of acrs_report_type

acrs_report_type
Property Damage Crash    84446
Injury Crash             42903
Fatal Crash                414

## Values of related_non_motorist

related_non_motorist
(blank)                                                                       120386
PEDESTRIAN                                                                      3813
Pedestrian                                                                      1330
BICYCLIST                                                                       1161
Cyclist (non-electric)                                                           306
OTHER                                                                            240
Scooter (electric)                                                               147
Cyclist (Electric)                                                               119
OTHER CONVEYANCE                                                                  80
MACHINE OPERATOR/RIDER                                                            38
OTHER PEDALCYCLIST                                                                26
Other Pedestrian (person in a building, skater, personal conveyance, etc.)        22
Occupant of Motor Vehicle Not in Transport                                        14
Wheelchair (electric)                                                             11
Unknown                                                                           10

## Values of light

light
DAYLIGHT                    63190
DARK LIGHTS ON              23739
Daylight                    20549
Dark - Lighted               7213
DARK NO LIGHTS               3503
DUSK                         2182
DAWN                         2004
Dark - Not Lighted           1278
DARK -- UNKNOWN LIGHTING     1113
(blank)                       815
UNKNOWN                       699
Dusk                          404
Dawn                          310
Unknown                       234
OTHER                         221

## Values of weather

weather
CLEAR         65516
Clear         23801
RAINING       11674
CLOUDY         9609
(blank)        7948
Rain           3025
Cloudy         2646
SNOW            877
UNKNOWN         649
FOGGY           429
Unknown         314
Snow            292
WINTRY MIX      252
OTHER           214
SLEET           130

## Values of surface_condition

surface_condition
DRY                  64948
Dry                  21445
(blank)              18836
WET                  15859
Wet                   4110
ICE                    682
SNOW                   602
UNKNOWN                407
Snow                   231
Ice/Frost              169
SLUSH                  132
OTHER                   99
Slush                   89
Other                   45
MUD, DIRT, GRAVEL       36

## Values of collision_type

collision_type
SAME DIR REAR END               25739
SINGLE VEHICLE                  16095
STRAIGHT MOVEMENT ANGLE         15240
OTHER                           13263
SAME DIRECTION SIDESWIPE         8891
Front to Rear                    7542
HEAD ON LEFT TURN                6334
Single Vehicle                   6313
Angle                            5662
Sideswipe, Same Direction        4632
HEAD ON                          2068
SAME DIRECTION RIGHT TURN        1985
SAME DIRECTION LEFT TURN         1836
Other                            1641
OPPOSITE DIRECTION SIDESWIPE     1599

## Bad or missing coordinates: 0.1%

## Date format sample: ['09/19/2024 09:45:00 AM', '10/07/2024 09:50:00 AM', '01/28/2024 07:50:00 PM']
## Unreadable dates: 0.0%
## Newest crash in file: 2026-12-01 22:51:00 | Oldest: 2015-01-01 00:30:00

## Crashes per year by severity

acrs_report_type  Fatal Crash  Injury Crash  Property Damage Crash
crash_date_time                                                   
2015                       34          4160                   7276
2016                       29          4425                   7649
2017                       26          4315                   7763
2018                       29          4208                   7632
2019                       32          4030                   7603
2020                       40          2658                   5372
2021                       33          2953                   6367
2022                       41          3160                   6855
2023                       34          3404                   7338
2024                       36          3412                   7181
2025                       39          3217                   7057
2026                       41          2961                   6353

### Source
- File: Crash Reporting – Incidents Data (bhju-22kf), downloaded 2026-12-09 as CSV
- Covers county and local roads; reports from MCPD, Gaithersburg, Rockville and Park Police
- Preliminary police data; records can be reclassified later
- Interstates likely under-covered (State Police crashes)

### Checks
- Columns: none missing
- Bad or missing coordinates: 0.1%   (must be under 15%)
- Unreadable dates: 0%             (must be under 1%)
- Newest crash: 2026-12-01 22:51:00                  (this is the site's "data through" date)
- Date format looks like: YYYY-MM-DD HH:MM:SS

### Decisions for the code
- Severity values: Fatal Crash / Injury Crash / Property Damage Crash -> code checks INJURY|FATAL, no change
- No-pedestrian value: blank. Mixed capitals (PEDESTRIAN / Pedestrian) handled by uppercasing
- Excluded from ped/bike: "Occupant of Motor Vehicle Not in Transport"
- Included in ped/bike: pedestrians, cyclists, e-scooters, wheelchairs, other conveyances

### Volume
- About 3,000 injury and 35–40 fatal crashes a year; 6,000–7,600 property-damage crashes
- 2020–2021 are lower (pandemic traffic); 2026 is nearly a full year
- Non-motorist crashes: about 6% of all crashes

### Words the profile factors rely on
- light contains DARK?                         Yes
- weather contains RAIN / SNOW / SLEET?        Yes
- surface_condition contains WET / ICE / SNOW? Yes
- collision_type contains REAR?                Yes
- collision_type contains LEFT / RIGHT / ANGLE? Yes

### All of the columns have two alternate spellings, so there's a different standard of reporting - for example "RAINING" and "Rain", or "DARK LIGHTS ON" and "Dark - Lighted".  

### Tuning (tune.py)
injury: 9985 crashes
  size 12, samples  5:  248 clusters,  52% clustered, median width  411 m,  237 within 1,200 m
  size 12, samples 10:  206 clusters,  44% clustered, median width  406 m,  198 within 1,200 m
  size 15, samples 10:  165 clusters,  41% clustered, median width  456 m,  152 within 1,200 m
  size 20, samples 10:  116 clusters,  36% clustered, median width  582 m,   98 within 1,200 m
  size 20, samples 15:  109 clusters,  34% clustered, median width  597 m,   92 within 1,200 m

pedbike: 2018 crashes
  size  6, samples  3:  104 clusters,  49% clustered, median width  555 m,   91 within 1,200 m
  size  6, samples  6:   78 clusters,  39% clustered, median width  509 m,   73 within 1,200 m
  size  8, samples  6:   50 clusters,  33% clustered, median width  645 m,   45 within 1,200 m
  size  8, samples  8:   39 clusters,  25% clustered, median width  524 m,   34 within 1,200 m

- Chose injury 15/10 (min_cluster_size 15, min_samples 10): 152 clusters within
  1,200 m, median width 456 m, 41% of 9,985 crashes clustered. Rejected 12/5
  (237 clusters, too many) and 20/10 (median 582 m, too wide).

- Chose ped/bike 8/8: 34 clusters within 1,200 m, median width 524 m, 25% of
  2,018 crashes clustered. Picked for stronger evidence per cluster (at least
  8 crashes in 3 years) over 6/6 (73 clusters, weaker evidence each).

- Added min_samples tuning: raising it removed loose groups without widening
  clusters, whereas raising min_cluster_size alone made clusters much wider.

- Drop clusters wider than 1,200 m as too spread out to call a hotspot. The
  tuning picture showed these were mostly loose rural groups.

- Split clusters wider than 800 m once, at a finer setting, if they have at
  least twice the minimum number of crashes (unchanged from plan).

- Keep only clusters with crashes in at least 2 of the 3 years, and at least as
  many crashes as min_cluster_size (15 injury, 8 ped/bike).

- max_cluster_size kept at 150 (injury) and 60 (ped/bike).

- Loosened the width target from 100–400 m to under about 500 m, since a
  450–500 m stretch of a major road is a meaningful corridor hotspot.

  - The above are captured within the SETTINGS line in cluster.py. 


### Running cluster.py
- Injury/fatal: 9,985 crashes -> 152 hotspots, 3 flagged Rising.
- Pedestrian/bike: 2,018 crashes -> 34 hotspots, 1 flagged Rising.
- All clusters within 1,200 m also passed the minimum-crash and 2-of-3-years rules.
- Rising is rare (about 2–3% of hotspots).  (Find usual level of the 2 years before, ignore random chance w/ Poisson distribution.  Then if the last 12 months are above that random chance limit AND the rise is at least 4 crashes above the usual level, then the spot is rising for whatever reason.  It may return to normal imminently, though.)

Results: 

 13.3/yr  Georgia Ave, Aspen Hill Rd                    Pedestrian or bike: 2.3× the county rate

pedbike: 34 clusters, 1 rising
    9.3/yr  Maryland Ave, Rockville Pike                  Rain or snow: 2.6× the county rate; Wet or icy road: 2.3× the county rate
    8.0/yr  Rockville Pike, Thompson Ave                  Darkness: 1.5× the county rate
    7.3/yr  Georgia Ave, Silver Spring Ave                
    6.0/yr  Georgia Ave, Aspen Hill Rd                    
    5.7/yr  Aspen Hill Rd, Connecticut Ave                
    5.3/yr  Halpine Rd, Congressional La                  
    5.3/yr  Georgia Ave, Colesville Rd                    
    5.0/yr  Great Seneca Hwy, Center Point Way            Weekend: 1.8× the county rate
    5.0/yr  16th St, W Falkland La                        
    5.0/yr  Shorefield Rd, Georgia Ave          