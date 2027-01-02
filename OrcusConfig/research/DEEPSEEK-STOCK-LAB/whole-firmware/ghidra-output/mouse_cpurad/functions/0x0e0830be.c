
void FUN_0e0830be(int param_1)

{
  uint uVar1;
  undefined4 *puVar2;
  int iVar3;
  int iVar4;
  byte bVar5;
  
  iVar3 = *(int *)(*(int *)(param_1 + 4) + 0x10);
  iVar4 = *(int *)(*(int *)(param_1 + 0x10) + 0xac);
  for (bVar5 = 0; (uint)bVar5 < (uint)*(byte *)(iVar4 + 0x36d); bVar5 = bVar5 + 1) {
    uVar1 = (uint)bVar5 << 1;
    if (((3 << (uVar1 & 0xff) & *(uint *)(iVar4 + 0x2a8)) >> (uVar1 & 0xff) & 0xfffffffd) == 0) {
      puVar2 = (undefined4 *)FUN_0e0830aa(*(undefined4 *)(param_1 + 4));
      *puVar2 = 0x8000000;
    }
  }
  *(undefined4 *)(iVar3 + 0x814) = 0xb;
  *(undefined4 *)(iVar3 + 0x810) = 0x43;
  *(uint *)(iVar3 + 0x18) = *(uint *)(iVar3 + 0x18) | 0x10;
  *(uint *)(iVar3 + 0x800) = *(uint *)(iVar3 + 0x800) & 0xfffff80f;
  *(byte *)(iVar4 + 0x36a) = *(byte *)(iVar4 + 0x36a) & 0xdf;
  return;
}

