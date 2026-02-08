import { get, post } from '@/utils/request'

export const returnUmbrella = (orderId, stationReturnId) => {
  return post('/umbrellas/return_', {
    order_id: orderId,
    station_return_id: stationReturnId
  })
}

export const getReturnResult = (orderId) => {
  return get('/umbrellas/return_/result', { order_id: orderId })
}

