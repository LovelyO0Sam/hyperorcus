
void thunk_FUN_0e0b97a8(int *param_1,undefined4 param_2)

{
  int iVar1;
  uint uVar2;
  int iVar3;
  uint uVar4;
  
  uVar4 = (uint)*(byte *)(param_1 + 1);
  iVar1 = FUN_0e0b9564(uVar4);
  if ((iVar1 == 0) || (iVar1 = FUN_0e0b9540(uVar4), iVar1 != 0)) {
    FUN_0e0c1b8a(param_2,0);
    return;
  }
  uVar2 = FUN_0e0b9520(uVar4);
  iVar1 = *param_1;
  iVar3 = 1 << (uVar2 & 0xff);
  switch(*(undefined1 *)(uVar4 * 0xc + DAT_0e0b9834 + 8)) {
  case 0:
    *(int *)(iVar1 + 0x308) = iVar3;
    break;
  case 1:
    *(int *)(iVar1 + 0x318) = iVar3;
    break;
  case 2:
    *(int *)(iVar1 + 0x328) = iVar3;
    break;
  case 3:
    *(int *)(iVar1 + 0x338) = iVar3;
    break;
  case 4:
    *(int *)(iVar1 + 0x348) = iVar3;
    break;
  case 5:
    *(int *)(iVar1 + 0x358) = iVar3;
    break;
  case 6:
    *(int *)(iVar1 + 0x368) = iVar3;
  }
  iVar1 = *param_1 + (short)uVar2 * 4;
  *(uint *)(iVar1 + 0x510) = *(uint *)(iVar1 + 0x510) & 0xfffffffc;
  return;
}

