
int FUN_0e0c4bdc(byte param_1,int param_2,uint param_3)

{
  int iVar1;
  uint uVar2;
  uint uVar3;
  uint uVar4;
  bool bVar5;
  byte local_30;
  undefined1 auStack_2f [19];
  
  if ((param_2 == 0) || (param_3 == 0)) {
LAB_0e0c4c4e:
    iVar1 = 0;
  }
  else {
    uVar3 = 0;
    uVar2 = ((int)(param_3 + 3) >> 2) - 1U & 0xffff;
    do {
      thunk_FUN_0e0c2814(auStack_2f,0,0xf);
      bVar5 = uVar2 != uVar3;
      uVar4 = param_3;
      if (bVar5) {
        uVar4 = 4;
      }
      uVar3 = uVar3 + 1 & 0xffff;
      local_30 = param_1 | (byte)(uVar3 << 4) | !bVar5 << 3;
      thunk_FUN_0e0c27fa(auStack_2f,param_2,uVar4);
      iVar1 = FUN_0e0c5a30(1,&local_30,5);
      if (iVar1 == 0) goto LAB_0e0c4c4e;
      param_2 = param_2 + uVar4;
      param_3 = param_3 - uVar4 & 0xffff;
    } while (uVar3 <= uVar2);
  }
  return iVar1;
}

