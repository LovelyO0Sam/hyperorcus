
void FUN_0e07c094(void)

{
  undefined4 *puVar1;
  int iVar2;
  int iVar3;
  uint uVar4;
  uint uVar5;
  code *pcVar6;
  uint uVar7;
  uint uVar8;
  
  iVar2 = DAT_0e07c0a4;
  puVar1 = DAT_0e07c0a0;
  uVar8 = 0;
  uVar4 = 0x40;
  iVar3 = DAT_0e07c0a4 + 0x100;
  do {
    if (*(int *)(iVar3 + uVar4) != 0) {
      *(undefined4 *)(iVar3 + uVar4) = 0;
      uVar8 = uVar8 | 1 << (uVar4 >> 2 & 0xff);
    }
    uVar4 = uVar4 + 4;
  } while (uVar4 != 0x60);
  uVar7 = 0x40;
  uVar4 = *(uint *)(iVar2 + 0x304);
  do {
    uVar5 = 1 << (uVar7 >> 2 & 0xff);
    if ((((uVar5 & uVar4 & 0xff0000) != 0) && ((uVar5 & uVar8) != 0)) &&
       (pcVar6 = (code *)*puVar1, pcVar6 != (code *)0x0)) {
      (*pcVar6)(uVar7 + 0x100 & 0xffff,puVar1[1]);
    }
    uVar7 = uVar7 + 4;
  } while (uVar7 != 0x60);
  return;
}

