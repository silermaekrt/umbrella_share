import { get, post } from '@/utils/request'

export const checkBorrow = () => {
  return get('/umbrellas/borrow/check')
}

export const createBorrowOrder = (umbrellaCode, stationBorrowId) => {
  return post('/umbrellas/borrow', {
    umbrella_code: umbrellaCode,
    station_borrow_id: stationBorrowId
  })
}

