
void FUN_0e03d530(void)

{
  DataSynchronizationBarrier(0xf);
  *(uint *)(DAT_0e03d54c + 0xc) = DAT_0e03d550 | *(uint *)(DAT_0e03d54c + 0xc) & 0x700;
  DataSynchronizationBarrier(0xf);
  do {
                    /* WARNING: Do nothing block with infinite loop */
  } while( true );
}

