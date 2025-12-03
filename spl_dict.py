spl_dict = {
    "Returns all events in internal index": 'search index=_internal',
    "Returns all events in internal index": 'search index=_internal',
    "Returns all events in _internal containing the word ERROR": 'search index=_internal "ERROR"',
    "Returns the top 5 hosts by event count": 'search index=_internal | stats count by host | sort -count | head 5',
    "Returns the counts events grouped by sourcetype": 'search index=_internal | stats count by sourcetype',
    "Returns events in index=_internal where the raw text contains status=404": 'search index=_internal "status=404"',
    "Returns a timechart of the count of events in index=_internal over the last 1 hour, grouped by sourcetype": 'search index=_internal earliest=-1h | timechart span=1m count by sourcetype',
    "Returns a new field called error_flag that is true if the raw event contains ERROR, otherwise false": 'search index=_internal | eval error_flag=if(like(_raw, "%ERROR%"), "true", "false")',
    "Returns all hosts in index=_internal that have logged more than 100 events in the last 30 minutes": 'search index=_internal earliest=-30m | stats count by host | where count > 100',
    "Returns data from index=_internal and index=main joined on the host field and show the combined event count per host": 'search index=_internal OR index=main | stats count by host index | chart sum(count) over host by index',
    "Returns the top 10 source values from index=_internal based on event count": 'search index=_internal | top source limit=10'
}