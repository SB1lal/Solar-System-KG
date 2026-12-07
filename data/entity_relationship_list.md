# Flat Entity and Relationship List — The Solar System

Extracted from `data/source_text.md` for **Task 1 (LPG Construction)** and **Appendix 1**.

## 1. Entities (32 Nodes)

### Star (1)
1. **Sun** (`:Star`) — `spectral_type: "G2V"`, `diameter_km: 1392700`, `mass_earth: 332950.0`, `age_billion_years: 4.6`

### Planets (8)
2. **Mercury** (`:Planet`) — `planet_type: "Terrestrial"`, `order_from_sun: 1`, `distance_au: 0.39`, `diameter_km: 4879`, `orbital_period_days: 88.0`, `has_rings: false`, `known_moons_total: 0`
3. **Venus** (`:Planet`) — `planet_type: "Terrestrial"`, `order_from_sun: 2`, `distance_au: 0.72`, `diameter_km: 12104`, `orbital_period_days: 224.7`, `has_rings: false`, `known_moons_total: 0`
4. **Earth** (`:Planet`) — `planet_type: "Terrestrial"`, `order_from_sun: 3`, `distance_au: 1.00`, `diameter_km: 12742`, `orbital_period_days: 365.25`, `has_rings: false`, `known_moons_total: 1`
5. **Mars** (`:Planet`) — `planet_type: "Terrestrial"`, `order_from_sun: 4`, `distance_au: 1.52`, `diameter_km: 6779`, `orbital_period_days: 687.0`, `has_rings: false`, `known_moons_total: 2`
6. **Jupiter** (`:Planet`) — `planet_type: "Gas Giant"`, `order_from_sun: 5`, `distance_au: 5.20`, `diameter_km: 139820`, `orbital_period_days: 4332.6`, `has_rings: true`, `known_moons_total: 115`
7. **Saturn** (`:Planet`) — `planet_type: "Gas Giant"`, `order_from_sun: 6`, `distance_au: 9.58`, `diameter_km: 116460`, `orbital_period_days: 10759.2`, `has_rings: true`, `known_moons_total: 293`
8. **Uranus** (`:Planet`) — `planet_type: "Ice Giant"`, `order_from_sun: 7`, `distance_au: 19.20`, `diameter_km: 50724`, `orbital_period_days: 30688.5`, `has_rings: true`, `known_moons_total: 29`
9. **Neptune** (`:Planet`) — `planet_type: "Ice Giant"`, `order_from_sun: 8`, `distance_au: 30.05`, `diameter_km: 49244`, `orbital_period_days: 60182.0`, `has_rings: true`, `known_moons_total: 16`

### Dwarf Planets (2)
10. **Ceres** (`:DwarfPlanet`) — `distance_au: 2.77`, `diameter_km: 939`, `orbital_period_days: 1680.0`, `discovery_year: 1801`
11. **Pluto** (`:DwarfPlanet`) — `distance_au: 39.48`, `diameter_km: 2377`, `orbital_period_days: 90560.0`, `discovery_year: 1930`

### Moons (11)
12. **Moon** (`:Moon`) — `diameter_km: 3474`, `orbital_period_days: 27.3`, `discovery_year: 0`
13. **Phobos** (`:Moon`) — `diameter_km: 22.5`, `orbital_period_days: 0.32`, `discovery_year: 1877`
14. **Deimos** (`:Moon`) — `diameter_km: 12.4`, `orbital_period_days: 1.26`, `discovery_year: 1877`
15. **Io** (`:Moon`) — `diameter_km: 3643`, `orbital_period_days: 1.77`, `discovery_year: 1610`
16. **Europa** (`:Moon`) — `diameter_km: 3122`, `orbital_period_days: 3.55`, `discovery_year: 1610`
17. **Ganymede** (`:Moon`) — `diameter_km: 5268`, `orbital_period_days: 7.15`, `discovery_year: 1610`
18. **Callisto** (`:Moon`) — `diameter_km: 4821`, `orbital_period_days: 16.69`, `discovery_year: 1610`
19. **Titan** (`:Moon`) — `diameter_km: 5150`, `orbital_period_days: 15.95`, `discovery_year: 1655`
20. **Enceladus** (`:Moon`) — `diameter_km: 504`, `orbital_period_days: 1.37`, `discovery_year: 1789`
21. **Rhea** (`:Moon`) — `diameter_km: 1528`, `orbital_period_days: 4.52`, `discovery_year: 1672`
22. **Triton** (`:Moon`) — `diameter_km: 2707`, `orbital_period_days: 5.88`, `discovery_year: 1846`

### Regions (4)
23. **Inner Solar System** (`:Region`) — `range_au: "0.3 - 2.0 AU"`
24. **Asteroid Belt** (`:Region`) — `range_au: "2.2 - 3.2 AU"`
25. **Outer Solar System** (`:Region`) — `range_au: "5.0 - 30.1 AU"`
26. **Kuiper Belt** (`:Region`) — `range_au: "30.0 - 50.0 AU"`

### Space Missions (6)
27. **Apollo 11** (`:SpaceMission`) — `agency: "NASA"`, `launch_year: 1969`, `mission_type: "Crewed Landing"`
28. **Voyager 1** (`:SpaceMission`) — `agency: "NASA"`, `launch_year: 1977`, `mission_type: "Flyby / Interstellar"`
29. **Voyager 2** (`:SpaceMission`) — `agency: "NASA"`, `launch_year: 1977`, `mission_type: "Grand Tour Flyby"`
30. **Cassini-Huygens** (`:SpaceMission`) — `agency: "NASA/ESA/ASI"`, `launch_year: 1997`, `mission_type: "Orbiter / Lander"`
31. **New Horizons** (`:SpaceMission`) — `agency: "NASA"`, `launch_year: 2006`, `mission_type: "Flyby"`
32. **Juno** (`:SpaceMission`) — `agency: "NASA"`, `launch_year: 2011`, `mission_type: "Orbiter"`

---

## 2. Explicit Relationships (48 Edges)

### Orbital Relationships (`ORBITS` — 21)
1. `Mercury -- ORBITS --> Sun`
2. `Venus -- ORBITS --> Sun`
3. `Earth -- ORBITS --> Sun`
4. `Mars -- ORBITS --> Sun`
5. `Jupiter -- ORBITS --> Sun`
6. `Saturn -- ORBITS --> Sun`
7. `Uranus -- ORBITS --> Sun`
8. `Neptune -- ORBITS --> Sun`
9. `Ceres -- ORBITS --> Sun`
10. `Pluto -- ORBITS --> Sun`
11. `Moon -- ORBITS --> Earth`
12. `Phobos -- ORBITS --> Mars`
13. `Deimos -- ORBITS --> Mars`
14. `Io -- ORBITS --> Jupiter`
15. `Europa -- ORBITS --> Jupiter`
16. `Ganymede -- ORBITS --> Jupiter`
17. `Callisto -- ORBITS --> Jupiter`
18. `Titan -- ORBITS --> Saturn`
19. `Enceladus -- ORBITS --> Saturn`
20. `Rhea -- ORBITS --> Saturn`
21. `Triton -- ORBITS --> Neptune`

### Regional Membership (`LOCATED_IN` — 10)
22. `Mercury -- LOCATED_IN --> Inner Solar System`
23. `Venus -- LOCATED_IN --> Inner Solar System`
24. `Earth -- LOCATED_IN --> Inner Solar System`
25. `Mars -- LOCATED_IN --> Inner Solar System`
26. `Ceres -- LOCATED_IN --> Asteroid Belt`
27. `Jupiter -- LOCATED_IN --> Outer Solar System`
28. `Saturn -- LOCATED_IN --> Outer Solar System`
29. `Uranus -- LOCATED_IN --> Outer Solar System`
30. `Neptune -- LOCATED_IN --> Outer Solar System`
31. `Pluto -- LOCATED_IN --> Kuiper Belt`

### Space Exploration (`EXPLORED` — 14)
32. `Apollo 11 -- EXPLORED {year: 1969} --> Moon`
33. `Voyager 1 -- EXPLORED {year: 1979} --> Jupiter`
34. `Voyager 1 -- EXPLORED {year: 1980} --> Saturn`
35. `Voyager 1 -- EXPLORED {year: 1980} --> Titan`
36. `Voyager 2 -- EXPLORED {year: 1979} --> Jupiter`
37. `Voyager 2 -- EXPLORED {year: 1981} --> Saturn`
38. `Voyager 2 -- EXPLORED {year: 1986} --> Uranus`
39. `Voyager 2 -- EXPLORED {year: 1989} --> Neptune`
40. `Voyager 2 -- EXPLORED {year: 1989} --> Triton`
41. `Cassini-Huygens -- EXPLORED {year: 2004} --> Saturn`
42. `Cassini-Huygens -- EXPLORED {year: 2005} --> Titan`
43. `Cassini-Huygens -- EXPLORED {year: 2005} --> Enceladus`
44. `Juno -- EXPLORED {year: 2016} --> Jupiter`
45. `New Horizons -- EXPLORED {year: 2015} --> Pluto`

### Spatial Ordering of Regions (`NEXT_REGION` — 3)
46. `Inner Solar System -- NEXT_REGION --> Asteroid Belt`
47. `Asteroid Belt -- NEXT_REGION --> Outer Solar System`
48. `Outer Solar System -- NEXT_REGION --> Kuiper Belt`
