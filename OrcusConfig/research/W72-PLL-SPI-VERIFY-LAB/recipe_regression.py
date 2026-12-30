from firmware import *
from checks65 import recipes
if __name__=='__main__':
 b,im=build();r=recipes(b,im);assert r['changed_recipe_abi_cases']==24;print(r)
