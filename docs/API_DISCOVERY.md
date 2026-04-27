# Waterinfo API Discovery

Discovery target:

```text
https://waterinfo.vlaanderen.be/station/01P11_007
```

The station page is a JavaScript app backed by KISTERS KiWIS endpoints under:

```text
https://waterinfo.vlaanderen.be/tsmpub/KiWIS/KiWIS
```

All observed calls use these common query parameters:

```text
service=kisters
type=queryServices
datasource=1
userId=PortalPublic
```

## Station Metadata

The station page URL contains `01P11_007`, while the API uses `station_no=P11_007`.

Observed request:

```text
request=getStationList
format=json
station_no=P11_007
returnfields=custom_attributes,station_name,station_no,station_id,station_latitude,station_longitude
```

Observed response shape is a header row followed by data rows:

```json
[
  ["station_name", "station_no", "station_id", "station_latitude", "station_longitude"],
  ["Loenhout_P", "P11_007", "12254", "51.3879742660747", "4.70512648952445"]
]
```

The real response includes additional custom attribute columns even when
`returnfields` asks for `custom_attributes`.

## Available Parameters

Observed request:

```text
request=getParameterList
format=json
station_no=P11_007
returnfields=stationparameter_id,stationparameter_name
```

For `P11_007`, observed parameter names include:

```text
N
Ni
Ntekort
SPI-1
SPI-3
N_voorspeld
NCum_voorspeld
Ntekort_voorspeld
SPI-1-voorspeld
SPI-3-voorspeld
CDI_voorspeld
```

## Available Time Series

Observed request:

```text
request=getTimeseriesList
format=json
station_no=P11_007
returnfields=ts_id,ts_name,ts_shortname,stationparameter_name,parametertype_name,station_name,station_latitude,station_longitude,ts_density,station_no
```

Observed precipitation measurement selected by the page:

```text
ts_id=35191042
ts_name=P.15
ts_shortname=15m.Total
stationparameter_name=N
parametertype_name=N
ts_density=35040
```

Other useful precipitation series at this station include:

```text
35185042 DagTotaal Day.Total N
35191042 P.15 15m.Total N
35192042 P.60 h.Total N
35188042 MaandTotaal Month.Total N
```

## Coverage

Observed request:

```text
request=getTimeseriesList
format=json
ts_id=35191042
returnfields=coverage
```

Observed response:

```json
[
  ["from", "to"],
  ["2004-05-02T01:00:00.000+02:00", "2026-04-27T16:15:00.000+02:00"]
]
```

## Measurement Values

The graph table button uses `getTimeseriesValues`.

Observed table request:

```text
request=getTimeseriesValues
format=dajson
ts_id=35191042,35191042
from=1776463200000
to=1777327200000
metadata=true
valuelocale=de
useprecision=false
```

For integration use, a single `ts_id` works:

```text
request=getTimeseriesValues
format=json
ts_id=35191042
from=1777291200000
to=1777299300000
metadata=true
```

The response is an array of time series payloads:

```json
[
  {
    "ts_id": "35191042",
    "station_name": "Loenhout_P",
    "station_latitude": "51.3879742660747",
    "station_longitude": "4.70512648952445",
    "parametertype_name": "N",
    "ts_name": "P.15",
    "ts_unitname": "millimeter",
    "ts_unitsymbol": "mm",
    "station_no": "P11_007",
    "station_id": "12254",
    "rows": "10",
    "columns": "Timestamp,Value",
    "data": [
      ["2026-04-27T14:00:00.000+02:00", 0.0],
      ["2026-04-27T14:15:00.000+02:00", 0.0]
    ]
  }
]
```

`format=json` and `format=dajson` both returned usable JSON for the tested values endpoint.

## Time Window Parameters

Confirmed working:

```text
from=<epoch milliseconds>
to=<epoch milliseconds>
```

Confirmed working:

```text
period=P1D
to=<epoch milliseconds>
```

The page also uses:

```text
period=P10D
period=P1Y
```

Recommended first implementation:

- Discover `ts_id` values from `getTimeseriesList`.
- Select a known useful series such as `stationparameter_name=N` and `ts_shortname=15m.Total`.
- Fetch a short recent window with `period=P1D`.
- Use the latest row as the Home Assistant sensor state.
- Keep the timestamp as an entity attribute.
