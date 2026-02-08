import {get } from '@/utils/request'

export const getNearbyStations = (latitude, longitude, radius, pageNum, pageSize) => {
    return get('/stations/nearby', {
        latitude,
        longitude,
        radius,
        page_num: pageNum,
        page_size: pageSize
    })
}

export const getStationDetail = (stationId) => {
    return get(`/stations/${stationId}`)
}

export const getStationUmbrellas = (stationId, pageNum, pageSize) => {
    return get(`/stations/${stationId}/umbrellas`, {
        page_num: pageNum,
        page_size: pageSize
    })
}