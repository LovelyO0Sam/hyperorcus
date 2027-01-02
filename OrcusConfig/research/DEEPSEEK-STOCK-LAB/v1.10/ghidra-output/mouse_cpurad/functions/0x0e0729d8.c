
undefined1 FUN_0e0729d8(undefined4 param_1,uint3 param_2)

{
  char cVar1;
  undefined4 uStack_c;
  
  uStack_c = (uint)param_2;
  FUN_0e0728e0();
  FUN_0e085400(0x5dc);
  *(undefined4 *)(DAT_0e072a44 + 8) = 0x80;
  FUN_0e085400(0x5dc);
  FUN_0e0728e0();
  FUN_0e085400(0x5dc);
  cVar1 = '\v';
  while( true ) {
    FUN_0e06db50(0,(int)&uStack_c + 3);
    if (uStack_c._3_1_ == 'Q') {
      return 1;
    }
    if (uStack_c._3_1_ == 'S') {
      return 2;
    }
    if (uStack_c._3_1_ == 'n') {
      return 4;
    }
    cVar1 = cVar1 + -1;
    if (cVar1 == '\0') break;
    FUN_0e085400(200);
  }
  return 0;
}

