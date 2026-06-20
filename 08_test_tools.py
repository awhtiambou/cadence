from core.transit import find_stops, next_departures, routes_at_stop

print("find_stops('Berri'):")
for s in find_stops("Berri"):
    print("  ", s)

print("\nnext_departures('Berri-UQAM', after 12:00:00):")
for d in next_departures("Berri-UQAM", "12:00:00"):
    print("  ", d)

print("\nroutes_at_stop('Berri-UQAM') (first 10):")
for r in routes_at_stop("Berri-UQAM")[:10]:
    print("  ", r)