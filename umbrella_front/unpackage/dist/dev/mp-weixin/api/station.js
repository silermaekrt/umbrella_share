"use strict";
const utils_request = require("../utils/request.js");
const getNearbyStations = (latitude, longitude, radius, pageNum, pageSize) => {
  return utils_request.get("/stations/nearby", {
    latitude,
    longitude,
    radius,
    page_num: pageNum,
    page_size: pageSize
  });
};
const getStationDetail = (stationId) => {
  return utils_request.get(`/stations/${stationId}`);
};
const getStationUmbrellas = (stationId, pageNum, pageSize) => {
  return utils_request.get(`/stations/${stationId}/umbrellas`, {
    page_num: pageNum,
    page_size: pageSize
  });
};
exports.getNearbyStations = getNearbyStations;
exports.getStationDetail = getStationDetail;
exports.getStationUmbrellas = getStationUmbrellas;
//# sourceMappingURL=../../.sourcemap/mp-weixin/api/station.js.map
