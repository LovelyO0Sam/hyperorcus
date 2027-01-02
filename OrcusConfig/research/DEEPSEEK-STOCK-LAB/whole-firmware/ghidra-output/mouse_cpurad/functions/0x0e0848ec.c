
undefined4 FUN_0e0848ec(int param_1,uint param_2,int param_3)

{
  undefined4 uVar1;
  int iVar2;
  int *piVar3;
  
  if ((param_2 < 0x20) &&
     (piVar3 = *(int **)(param_1 + 4), (int)(((uint)piVar3[1] >> (param_2 & 0xff)) << 0x1f) < 0)) {
    if (param_3 == 0) {
      iVar2 = (param_2 & 0x3f) * 4;
      *(undefined4 *)(*piVar3 + iVar2) = 1;
      FUN_0e085394(0xc);
      *(undefined4 *)(*piVar3 + iVar2) = 1;
      uVar1 = 0;
    }
    else {
      uVar1 = 0xffffff86;
    }
  }
  else {
    uVar1 = 0xffffffea;
  }
  return uVar1;
}

