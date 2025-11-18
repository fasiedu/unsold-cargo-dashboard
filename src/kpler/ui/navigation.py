from kpler.ui.commons.home import MainPage
from kpler.ui.features.my_feature.navigation import navigation as refinery_runs_navigation


navigation = [
    MainPage(),
    *refinery_runs_navigation,
]
