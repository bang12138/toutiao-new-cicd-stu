import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import pinia from './store'

import {
  Button,
  NavBar,
  Tabbar,
  TabbarItem,
  List,
  PullRefresh,
  Empty,
  Form,
  Field,
  Image,
  Icon,
  Popup
} from 'vant'

import 'vant/lib/index.css'
import './style.css'

import { setupI18n } from './i18n'
import { useThemeStore } from './store/theme'

const app = createApp(App)

app.use(setupI18n())

app.use(Button)
app.use(NavBar)
app.use(Tabbar)
app.use(TabbarItem)
app.use(List)
app.use(PullRefresh)
app.use(Empty)
app.use(Form)
app.use(Field)
app.use(Image)
app.use(Icon)
app.use(Popup)

app.use(router)
app.use(pinia)

useThemeStore().initTheme()

app.mount('#app')
