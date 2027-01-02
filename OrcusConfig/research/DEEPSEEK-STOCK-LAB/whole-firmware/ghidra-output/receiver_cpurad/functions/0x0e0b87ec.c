
undefined4 FUN_0e0b87ec(int param_1)

{
  undefined2 uVar1;
  int iVar2;
  undefined1 uVar3;
  int iVar4;
  undefined4 uVar5;
  undefined1 uVar6;
  uint uVar7;
  undefined1 uVar8;
  int iVar9;
  
  iVar9 = *(int *)(param_1 + 0x10);
  iVar4 = FUN_0e0babbc(DAT_0e0b88e0);
  if (iVar4 != 0) {
    return 0xfffffffb;
  }
  *(undefined1 *)(iVar9 + 0x10a) = 3;
  uVar7 = (*(uint *)(DAT_0e0b88e4 + 200) & 0x7f) >> 4;
  if (uVar7 - 6 < 2) {
    *(undefined2 *)(iVar9 + 0x108) = 0x1e;
    goto LAB_0e0b8816;
  }
  switch(*(uint *)(DAT_0e0b88e4 + 200) & 0xf) {
  case 0:
    iVar4 = 500;
    break;
  case 1:
    iVar4 = 0xfa;
    break;
  case 2:
    iVar4 = 0x96;
    break;
  case 3:
    iVar4 = 100;
    break;
  case 4:
    iVar4 = 0x4b;
    break;
  case 5:
    iVar4 = 0x32;
    break;
  case 6:
    iVar4 = 0x1e;
    break;
  case 7:
    iVar4 = 0x14;
    break;
  default:
    goto switchD_0e0b884a_default;
  }
  uVar1 = (undefined2)iVar4;
  *(undefined2 *)(iVar9 + 0x108) = uVar1;
  iVar2 = DAT_0e0b88f0;
  if (uVar7 == 2) {
    uVar3 = 7;
    uVar6 = 0xb;
LAB_0e0b8870:
    *(undefined2 *)(DAT_0e0b88f0 + 0xc) = uVar1;
    *(ushort *)(iVar2 + 0x10) = ~((ushort)~(ushort)((uint)(iVar4 << 0x11) >> 0x10) >> 1);
    uVar8 = 5;
    *(undefined1 *)(iVar2 + 0xe) = uVar3;
    *(undefined1 *)(iVar2 + 0x12) = uVar6;
  }
  else {
    if (uVar7 != 3) {
      if (uVar7 != 0) {
switchD_0e0b884a_default:
        return 0xffffffea;
      }
      uVar3 = 6;
      uVar6 = 10;
      goto LAB_0e0b8870;
    }
    *(undefined2 *)(DAT_0e0b88f0 + 0xc) = uVar1;
    *(undefined1 *)(iVar2 + 0xe) = 8;
    uVar8 = 4;
  }
  *(undefined1 *)(iVar9 + 0x10a) = uVar8;
  *(uint *)(iVar9 + 0x110) = ((*(uint *)(DAT_0e0b88e4 + 200) & 0xfffffff) >> 0x10) * 1000;
LAB_0e0b8816:
  iVar4 = *(int *)(DAT_0e0b88e4 + 0xd8);
  *(int *)(iVar9 + 0x10c) = iVar4;
  if (iVar4 == -1) {
    return 0xffffffed;
  }
  FUN_0e0c268e(iVar9 + 0xd0,DAT_0e0b88e8,0);
  uVar5 = FUN_0e0b8500(iVar9,5,DAT_0e0b88ec);
  return uVar5;
}

