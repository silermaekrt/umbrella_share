<script>
import { BASE_URL } from '@/utils/request'

export default {
	globalData: {
		baseUrl: BASE_URL
	},
	onLaunch: function() {
		console.log('App Launch')
	},
	onShow: function() {
		console.log('App Show')
	},
	onHide: function() {
		console.log('App Hide')
	}
}
</script>

<style>
	/*每个页面公共css */
	@import '@/styles/common.scss';
</style>
