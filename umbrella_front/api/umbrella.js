import { get, post } from '@/utils/request'

export const scanUmbrella = (code) => {
  return get('/umbrellas/scan', { code })
}

