(function () {
  'use strict';
  var places = Array.isArray(window.EEL_PLACES) ? window.EEL_PLACES : [];
  var mapElement = document.getElementById('catchment-map');
  var list = document.getElementById('place-list');
  var status = document.getElementById('map-status');
  var map, layers = {}, markers = [];
  var base = mapElement.dataset.base;

  function node(tag, className, text) {
    var el = document.createElement(tag);
    if (className) el.className = className;
    if (text) el.textContent = text;
    return el;
  }
  function sourceLink(place) {
    var link = node('a', '', place.sourceLabel || 'Read the source ↗');
    link.href = place.source;
    return link;
  }
  function makePopup(place) {
    var container = node('div');
    container.appendChild(node('span', 'popup-type', place.category));
    container.appendChild(node('h3', '', place.name));
    container.appendChild(node('p', '', place.detail || place.summary));
    if (place.source) container.appendChild(sourceLink(place));
    return container;
  }
  function showPlace(index) {
    if (!map || !markers[index]) return;
    map.setView(markers[index].getLatLng(), 13);
    markers[index].openPopup();
    mapElement.scrollIntoView({behavior: 'smooth', block: 'center'});
  }
  places.forEach(function (place, index) {
    var card = node('article', 'place-card');
    card.appendChild(node('p', 'place-type', place.category));
    card.appendChild(node('h3', '', place.name));
    card.appendChild(node('p', '', place.summary));
    var actions = node('div', 'place-actions');
    var button = node('button', 'place-button', 'Find on map ↗');
    button.type = 'button';
    button.addEventListener('click', function () { showPlace(index); });
    actions.appendChild(button);
    if (place.source) actions.appendChild(sourceLink(place));
    card.appendChild(actions);
    list.appendChild(card);
  });
  if (!window.L) {
    status.appendChild(document.createTextNode(' The interactive map could not load; the geographic overview and place sources remain available.'));
    document.querySelectorAll('.map-view, .place-button').forEach(function (button) { button.disabled = true; button.hidden = true; });
    return;
  }
  mapElement.hidden = false;
  document.getElementById('map-fallback').hidden = true;
  map = L.map(mapElement, {scrollWheelZoom: false}).setView([52.38, 0.22], 10);
  var tileWarning = false;
  var tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19, attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap contributors</a>'
  }).addTo(map);
  tiles.on('tileerror', function () {
    if (!tileWarning) { status.appendChild(document.createTextNode(' Map tiles could not be loaded; the catchment outlines and place markers may still be available.')); tileWarning = true; }
  });
  places.forEach(function (place, index) {
    if (!Number.isFinite(place.lat) || !Number.isFinite(place.lon)) return;
    markers[index] = L.marker([place.lat, place.lon], {title: place.name, icon: L.divIcon({className:'story-marker', iconSize:[18,18], iconAnchor:[9,9]})})
      .bindPopup(makePopup(place)).addTo(map);
  });
  function renderData(data, key) {
    var isLocal = key === 'local';
    var polygons = L.geoJSON(data, {
      filter: function (feature) { return /Polygon$/.test(feature.geometry.type); },
      style: isLocal ? {color:'#43755b', weight:2, fillColor:'#94bd8e', fillOpacity:0.25} : {color:'#899d7e', weight:1, dashArray:'4 5', fillColor:'#d9e4ce', fillOpacity:0.08},
      interactive:false
    });
    var rivers = L.geoJSON(data, {
      filter: function (feature) { return /LineString$/.test(feature.geometry.type); },
      style: {color:'#387f9d', weight:isLocal ? 2.5 : 1.4, opacity:isLocal ? 0.9 : 0.6},
      interactive:false
    });
    layers[key] = L.featureGroup([polygons, rivers]);
    if (isLocal) layers[key].addTo(map);
    if (isLocal && polygons.getBounds().isValid()) map.fitBounds(polygons.getBounds(), {padding:[25,25], maxZoom:11});
  }
  Promise.allSettled([
    fetch(base + 'south-level.geojson').then(function (response) { if (!response.ok) throw Error('Data unavailable'); return response.json(); }).then(function (data) { renderData(data, 'local'); }),
    fetch(base + 'cam-ely-ouse.geojson').then(function (response) { if (!response.ok) throw Error('Data unavailable'); return response.json(); }).then(function (data) { renderData(data, 'wider'); }),
    fetch(base + 'great-ouse-open-rivers.geojson').then(function (response) { if (!response.ok) throw Error('Data unavailable'); return response.json(); }).then(function (data) { L.geoJSON(data, {style: {color:'#286b88', weight:2.5, opacity:0.9}, interactive:false}).addTo(map); }),
    fetch(base + 'bedford-ouse-river.geojson').then(function (response) { if (!response.ok) throw Error('Data unavailable'); return response.json(); }).then(function (data) { L.geoJSON(data, {style: {color:'#387f9d', weight:2.5, opacity:0.9}, interactive:false}).addTo(map); })
  ]).then(function (results) {
    if (results.some(function (result) { return result.status === 'rejected'; })) {
      status.appendChild(document.createTextNode(' Some boundary data could not be loaded; place markers remain available.'));
    }
  });
  document.querySelectorAll('.map-view').forEach(function (button) {
    button.addEventListener('click', function () {
      var key = button.dataset.view;
      if (key === 'river') {
        document.querySelectorAll('.map-view').forEach(function (other) { other.classList.toggle('active', other === button); other.setAttribute('aria-pressed', String(other === button)); });
        if (layers.wider && map.hasLayer(layers.wider)) map.removeLayer(layers.wider);
        var bounds = L.latLngBounds(places.filter(function (p) { return Number.isFinite(p.lat) && Number.isFinite(p.lon); }).map(function (p) { return [p.lat, p.lon]; }));
        if (bounds.isValid()) map.fitBounds(bounds, {padding:[35,35], maxZoom:10});
        return;
      }
      if (!layers[key]) { status.textContent = 'The requested boundary is still loading or is unavailable. Please try again.'; return; }
      document.querySelectorAll('.map-view').forEach(function (other) { other.classList.toggle('active', other === button); other.setAttribute('aria-pressed', String(other === button)); });
      if (key === 'wider') layers.wider.addTo(map); else if (layers.wider && map.hasLayer(layers.wider)) map.removeLayer(layers.wider);
      map.fitBounds(layers[key].getBounds(), {padding:[25,25], maxZoom:11});
    });
  });
}());
