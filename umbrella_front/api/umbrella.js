import { get, post } from '@/utils/request'

export const scanUmbrella = (code) => {
  return get('/umbrellas/scan', { code })
}

export const validateUmbrella = (umbrellaCode, stationId) => {
  return post('/umbrellas/scan', {
    umbrella_code: umbrellaCode,
    station_id: stationId
  })
}

export const getUmbrellaDetail = (umbrellaId) => {
  return get(`/umbrellas/${umbrellaId}`)
}

