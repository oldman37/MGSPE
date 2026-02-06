import { Building2, Flame, School, Droplets } from 'lucide-react';
import type { ProjectionYear } from '../types';

interface TriggeredEventsProps {
  projections: ProjectionYear[];
}

interface TriggeredEventDisplay {
  name: string;
  year: number;
  population: number;
}

const getEventIcon = (name: string) => {
  const lowerName = name.toLowerCase();
  if (lowerName.includes('fire')) return <Flame className="w-4 h-4" />;
  if (lowerName.includes('school')) return <School className="w-4 h-4" />;
  if (lowerName.includes('water')) return <Droplets className="w-4 h-4" />;
  return <Building2 className="w-4 h-4" />;
};

export function TriggeredEvents({ projections }: TriggeredEventsProps) {
  const allEvents: TriggeredEventDisplay[] = [];
  
  projections.forEach((projection) => {
    projection.triggered_events.forEach((eventName) => {
      allEvents.push({ 
        name: eventName, 
        year: projection.year,
        population: projection.population 
      });
    });
  });

  return (
    <div className="bg-white rounded-xl shadow-card border border-gray-100 overflow-hidden h-full">
      <div className="flex items-center justify-between px-5 py-4 bg-navy-900">
        <h3 className="text-base font-bold text-white">Capital Triggers</h3>
        {allEvents.length > 0 && (
          <span className="text-xs font-bold text-navy-900 bg-gold-400 px-2.5 py-1 rounded-full">
            {allEvents.length} event{allEvents.length !== 1 ? 's' : ''}
          </span>
        )}
      </div>

      <div className="p-5">
        {allEvents.length === 0 ? (
          <div className="flex items-center gap-3 p-4 bg-navy-50 rounded-lg border border-navy-100">
            <div className="w-10 h-10 bg-navy-100 rounded-lg flex items-center justify-center">
              <Building2 className="w-5 h-5 text-navy-500" />
            </div>
            <div>
              <p className="text-sm font-semibold text-navy-700">No triggered events</p>
              <p className="text-xs text-navy-500">Thresholds not reached</p>
            </div>
          </div>
        ) : (
          <div className="space-y-3">
            {allEvents.map((event, index) => (
              <div key={index} className="p-4 bg-gold-50 border border-gold-200 rounded-xl transition-all hover:shadow-md">
                <div className="flex items-start gap-3">
                  <div className="w-10 h-10 bg-gold-500 rounded-lg flex items-center justify-center text-navy-900 flex-shrink-0 shadow-sm">
                    {getEventIcon(event.name)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-bold text-navy-900">{event.name}</p>
                    <p className="text-xs text-navy-600 mt-0.5 font-medium">
                      Year {event.year} • Pop. {Math.round(event.population).toLocaleString()}
                    </p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
