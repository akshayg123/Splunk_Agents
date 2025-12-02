
spl_dict = {
    "Returns all events in _main": 'index=_internal',
    "Returns all events in _internal containing the word ERROR": 'index=_internal "ERROR"',
    "Returns the top 5 hosts by event count": 'index=_internal | stats count by host | sort -count | head 5',
    "Retuens the counts events grouped by sourcetype": 'index=_internal | stats count by sourcetype',
    "Returns events in index=_internal where the raw text contains status=4:4": 'index=_internal "status=4:4"',
    "Returns a timechart of the count of events in index=_internal over the last 1 hour, grouped by sourcetype": 'index=_internal | timechart span=1m count by sourcetype',
    "Returns a new field called error_flag that is true if the raw event contains ERROR, otherwise false": 'index=_internal | eval error_flag=if(like(_raw, "%ERROR%"), true, false)',
    "Returns all hosts in index=_internal that have logged more than 100 events in the last 30 minutes": 'index=_internal | stats count as internal_count by host | join host [search index=main | stats count as main_count by host] | eval total_count = internal_count + main_count',
    "Returns data from index=_internal and index=main on the host field and show the combined event count per host": 'index=_internal | stats count as internal_count by host | join host [search index=main | stats count as main_count by host] | eval total_count = internal_count + main_count',
    "Returns the top 10 source values from index=_internal based on event count": 'index=_internal | top source limit=10'
}
