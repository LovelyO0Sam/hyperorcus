
void FUN_0e06ef7c(void)

{
  ushort uVar1;
  int *piVar2;
  undefined4 *puVar3;
  undefined2 uVar4;
  uint uVar5;
  uint uVar6;
  uint uVar7;
  int iVar8;
  uint uVar9;
  int *piVar10;
  undefined2 local_54;
  undefined1 auStack_52 [66];
  
  FUN_0e0886b6(auStack_52,0,0x42);
  piVar2 = DAT_0e06f068;
  local_54 = 0xffff;
  FUN_0e0886b6(DAT_0e06f06c,0,0x30c);
  if ((*piVar2 != 0x570) ||
     (uVar1 = *(ushort *)((int)piVar2 + 0x56a), uVar6 = FUN_0e08060a(piVar2,0x15a,0), uVar1 != uVar6
     )) {
    piVar10 = DAT_0e06f068;
    iVar8 = 0;
    *piVar2 = 0x570;
    do {
      iVar8 = iVar8 + 1;
      FUN_0e088668((int)piVar10 + 0x19,&local_54,0x44);
      piVar10 = piVar10 + 0x11;
    } while (iVar8 != 0x14);
    piVar2[2] = -1;
    piVar2[3] = -1;
    piVar2[4] = 0xffff;
    piVar10 = DAT_0e06f068;
    piVar2[1] = 0x32000;
    piVar2[5] = 0;
    uVar4 = FUN_0e08060a(piVar10,0x15a,0);
    *(undefined2 *)((int)piVar2 + 0x56a) = uVar4;
    FUN_0e07381c(0x20,0);
  }
  uVar7 = 0;
  uVar9 = 0;
  uVar5 = 0;
  uVar6 = 0;
  do {
    if (((uint)piVar2[((uVar7 & 0xffff) >> 5) + 2] >> (uVar7 & 0x1f) & 1) == 0) {
      if (uVar9 < uVar6) {
        uVar9 = uVar6;
      }
      uVar6 = 0;
    }
    else {
      uVar5 = uVar5 + 1 & 0xffff;
      uVar6 = uVar6 + 1 & 0xffff;
    }
    uVar7 = uVar7 + 1;
  } while (uVar7 != 100);
  if (uVar9 < uVar5 >> 1) {
    FUN_0e06ee80();
  }
  FUN_0e0886b6(DAT_0e06f070,0,0x10e);
  puVar3 = DAT_0e06f074;
  *DAT_0e06f074 = 0;
  *(undefined1 *)(puVar3 + 1) = 0;
  return;
}

