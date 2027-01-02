
void FUN_0e0bf900(int param_1,uint *param_2,undefined4 param_3,undefined4 param_4)

{
  int iVar1;
  undefined4 uVar2;
  uint uVar3;
  undefined4 uVar4;
  
  uVar4 = param_3;
  iVar1 = FUN_0e0b5cf0(*(undefined1 *)(param_1 + 10));
  iVar1 = *(int *)(iVar1 + 0x1c);
  uVar3 = *param_2 + 0x1f & 0xffffffe0;
  uVar2 = *(undefined4 *)(iVar1 + 4);
  *param_2 = uVar3;
  iVar1 = FUN_0e0bb2d4(uVar2,0x20,uVar3,iVar1,param_3,param_4,uVar4);
  if (iVar1 == 0) {
    *param_2 = 0;
  }
  return;
}

