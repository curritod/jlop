import os
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import matplotlib as mpl

from .colors import set_colorcycle

REGISTRY_STYLES = {
	'modern': {
		'font'  : 'TexGyreHero/texgyreheros-regular.otf',
		'style' : 'modern.mplstyle',
		'color' : 'ibm',
	},
	'classic': {
		'font'  : 'BaKoMa/cmr10.ttf',
		'style' : 'classic.mplstyle',
		'color' : 'ibm',
	},
	'prd': {
		'font'  : None,
		'style' : 'prd.mplstyle',
		'color' : 'ibm',
	},
	'retro': {
		'font'  : 'Hershey/JlopHersheyComplex.ttf',
		'style' : 'retro.mplstyle',
		'color' : 'hoyce',
	},
	'idl': {
		'font'  : 'Hershey/JlopHersheySimplex.ttf',
		'style' : ['retro.mplstyle', 'idl.mplstyle'],
		'color' : 'hoyce',
	},
	'futuristic':{
		'font'  : 'KulimPark/KulimPark-Regular.ttf',
		'style' : 'default.mplstyle',
		'color' : 'hoyce',
	},
	'handwritten': {
		'font': 'Pecita/Pecita.otf',
		'style' : 'default.mplstyle',
		'color' : 'prism',
	}
}

def set_style(style):

	#Check that style is avaliable
	if style not in REGISTRY_STYLES:
		raise ValueError(f'No style named {style}. Avaliable styles are {REGISTRY_STYLES.keys()}')

	#Reset to matplotlib defaults
	plt.style.use('default')
	set_mplstyle('default.mplstyle')

	#Setup style
	set_font(REGISTRY_STYLES[style]['font'])
	set_mplstyle(REGISTRY_STYLES[style]['style'])
	set_colorcycle(REGISTRY_STYLES[style]['color'])

	return 

def set_font(font_file):

	#Styles that get their font from elsewhere (e.g. LaTeX)
	if font_file is None:
		return

	#Load font file
	dir_src = os.path.dirname(__file__)
	dir_src_fonts  = os.path.join(dir_src, 'fonts')
	font_path = os.path.join(dir_src_fonts, font_file)

	#Add font to matplotlib font manager and set it as the font family
	fm.fontManager.addfont(font_path)
	prop = fm.FontProperties(fname=font_path)
	plt.rcParams['font.family'] = prop.get_name()

	return

def set_mplstyle(mplstyle_file):
	
	#Load mplstyle file(s); later files override earlier ones
	dir_src = os.path.dirname(__file__)
	dir_src_styles = os.path.join(dir_src, 'styles')
	if isinstance(mplstyle_file, str):
		mplstyle_file = [mplstyle_file]
	style_paths = [os.path.join(dir_src_styles, f) for f in mplstyle_file]
	
	#Set mplstyle
	plt.style.use(style_paths)

	return