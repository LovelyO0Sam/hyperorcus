
int FUN_0e041370(uint param_1,int param_2)

{
  int iVar1;
  
  if (param_1 < 0x8000) {
    iVar1 = 4;
  }
  else {
    iVar1 = 8;
  }
  return 0x1f - LZCOUNT((param_2 + 1) - (iVar1 + 8U >> 3));
}

